/// Wiedergabe der Server-Audioantwort (Base64-WAV, Piper).
///
/// Die Bytes werden in eine temporäre Datei geschrieben, abgespielt und
/// danach sowie bei Unterbrechung/Abbruch gelöscht. Der Wiedergabepegel
/// wird aus den echten PCM-Samples des WAV berechnet (Fenster-RMS), damit
/// die Sprachwolke der tatsächlichen Ausgabe folgt.
library;

import 'dart:async';
import 'dart:io';
import 'dart:math' as math;
import 'dart:typed_data';

import 'package:just_audio/just_audio.dart';
import 'package:path_provider/path_provider.dart';

enum PlaybackState { playing, idle, error }

class AudioPlayerService {
  AudioPlayerService({AudioPlayer? player}) : _player = player ?? AudioPlayer();

  final AudioPlayer _player;
  final _states = StreamController<PlaybackState>.broadcast();
  final _levels = StreamController<double>.broadcast();
  StreamSubscription<PlayerState>? _stateSub;
  StreamSubscription<Duration>? _positionSub;
  File? _tempFile;
  List<double> _envelope = const [];
  int _generation = 0;

  Stream<PlaybackState> get states => _states.stream;
  Stream<double> get levels => _levels.stream;

  void _ensureListeners() {
    _stateSub ??= _player.playerStateStream.listen((state) {
      if (state.processingState == ProcessingState.completed) {
        unawaited(_finish());
      }
    });
    _positionSub ??= _player.positionStream.listen((position) {
      if (_envelope.isEmpty) return;
      final windowMs = 90;
      final index = (position.inMilliseconds ~/ windowMs).clamp(
        0,
        _envelope.length - 1,
      );
      if (!_levels.isClosed) _levels.add(_envelope[index]);
    });
  }

  Future<void> _finish() async {
    if (!_states.isClosed) _states.add(PlaybackState.idle);
    if (!_levels.isClosed) _levels.add(0);
    await _cleanupFile();
  }

  /// Spielt ein vollständiges Antwort-Audio; Fehler werden als Zustand
  /// gemeldet, die Textantwort bleibt verfügbar.
  Future<void> play(List<int> bytes, {required String format}) async {
    _ensureListeners();
    final generation = ++_generation;
    await _player.stop().catchError((_) {});
    await _cleanupFile();
    if (generation != _generation) return;
    try {
      _envelope = wavEnvelope(bytes);
      final dir = await getTemporaryDirectory();
      final ext = format.contains('wav')
          ? 'wav'
          : format.contains('mp4') || format.contains('m4a')
          ? 'm4a'
          : 'audio';
      final file = File(
        '${dir.path}/css_voice_reply_${DateTime.now().microsecondsSinceEpoch}.$ext',
      );
      _tempFile = file;
      await file.writeAsBytes(bytes, flush: true);
      if (generation != _generation) return;
      await _player.setFilePath(file.path);
      unawaited(
        _player
            .play()
            .then((_) async {
              if (generation == _generation &&
                  _player.processingState == ProcessingState.ready) {
                // play() löst erst am Ende auf; Zustand kommt über Stream.
              }
            })
            .catchError((_) {}),
      );
      // Tatsächliches Spielen bestimmt «speaking», nicht das Server-Event.
      unawaited(
        _player.playerStateStream
            .firstWhere(
              (s) =>
                  s.playing || s.processingState == ProcessingState.completed,
            )
            .then((s) {
              if (generation == _generation && s.playing) {
                if (!_states.isClosed) _states.add(PlaybackState.playing);
              }
            })
            .catchError((_) {}),
      );
    } catch (_) {
      if (generation == _generation) {
        if (!_states.isClosed) _states.add(PlaybackState.error);
        if (!_levels.isClosed) _levels.add(0);
      }
      await _cleanupFile();
    }
  }

  /// Sofort stoppen (Unterbrechung) und Temp-Datei löschen.
  Future<void> stop() async {
    _generation++;
    _envelope = const [];
    try {
      await _player.stop();
    } catch (_) {}
    if (!_levels.isClosed) _levels.add(0);
    await _cleanupFile();
  }

  Future<void> _cleanupFile() async {
    final file = _tempFile;
    _tempFile = null;
    if (file == null) return;
    try {
      if (await file.exists()) await file.delete();
    } catch (_) {}
  }

  Future<void> dispose() async {
    await stop();
    await _stateSub?.cancel();
    await _positionSub?.cancel();
    await _player.dispose();
    await _states.close();
    await _levels.close();
  }
}

/// RMS-Hüllkurve (0.0–1.0) aus PCM16-WAV; für Nicht-WAV leer (Pegel 0).
List<double> wavEnvelope(List<int> bytes, {int windowMs = 90}) {
  if (bytes.length < 44) return const [];
  final data = bytes is Uint8List ? bytes : Uint8List.fromList(bytes);
  final view = ByteData.sublistView(data);
  // RIFF/WAVE + PCM (Format 1), 16 Bit: Header tolerant überspringen.
  if (view.getUint32(0, Endian.little) != 0x46464952) return const [];
  var offset = 12;
  var sampleRate = 22050;
  var bitsPerSample = 16;
  int? dataOffset;
  int? dataLength;
  while (offset + 8 <= data.length) {
    final chunkId = view.getUint32(offset, Endian.little);
    final chunkSize = view.getUint32(offset + 4, Endian.little);
    if (chunkId == 0x20746d66) {
      // "fmt "
      if (chunkSize >= 16) {
        sampleRate = view.getUint32(offset + 12, Endian.little);
        bitsPerSample = view.getUint16(offset + 22, Endian.little);
      }
    } else if (chunkId == 0x61746164) {
      // "data"
      dataOffset = offset + 8;
      dataLength = chunkSize;
      break;
    }
    offset += 8 + chunkSize + (chunkSize.isOdd ? 1 : 0);
  }
  if (dataOffset == null || dataLength == null || bitsPerSample != 16) {
    return const [];
  }
  final windowSamples = math.max(1, sampleRate * windowMs ~/ 1000);
  final totalSamples = math.min(
    dataLength ~/ 2,
    (data.length - dataOffset) ~/ 2,
  );
  final envelope = <double>[];
  for (var start = 0; start < totalSamples; start += windowSamples) {
    final end = math.min(start + windowSamples, totalSamples);
    var sum = 0.0;
    for (var i = start; i < end; i++) {
      final sample = view.getInt16(dataOffset + i * 2, Endian.little) / 32768.0;
      sum += sample * sample;
    }
    final rms = math.sqrt(sum / (end - start));
    envelope.add((rms * 5).clamp(0.0, 1.0));
  }
  return envelope;
}

void unawaited(Future<dynamic>? future) {
  future?.catchError((_) {});
}
