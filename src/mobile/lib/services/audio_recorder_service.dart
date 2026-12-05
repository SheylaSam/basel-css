/// Mikrofonaufnahme für Android/iOS.
///
/// Das `record`-Paket schreibt AAC im MP4-Container (.m4a) in eine
/// temporäre Datei; diese Bytes bilden zusammen genau einen gültigen
/// Container und werden als binäre Frames an den Server gesendet
/// (PyAV/faster-whisper dekodiert MP4, siehe src/voice/asr.py).
library;

import 'dart:async';
import 'dart:io';

import 'package:path_provider/path_provider.dart';
import 'package:record/record.dart';

import '../config/app_config.dart';

enum RecorderErrorKind { denied, notFound, busy, unsupported, generic }

class RecorderException implements Exception {
  const RecorderException(this.message, this.kind);
  final String message;
  final RecorderErrorKind kind;
  @override
  String toString() => message;
}

class RecordedAudio {
  const RecordedAudio({required this.bytes, required this.mimeType});
  final List<int> bytes;
  final String mimeType;
}

class AudioRecorderService {
  AudioRecorderService({AudioRecorder? recorder})
    : _recorder = recorder ?? AudioRecorder();

  final AudioRecorder _recorder;
  StreamSubscription<Amplitude>? _amplitudeSub;
  Timer? _maxTimer;
  Timer? _silenceTimer;
  File? _file;
  bool _cancelled = false;

  void Function(double level)? onLevel;
  void Function()? onSilence;
  void Function()? onLimit;

  Future<bool> hasPermission() async {
    try {
      return await _recorder.hasPermission();
    } catch (_) {
      return false;
    }
  }

  Future<bool> isEncoderSupported() async {
    try {
      return await _recorder.isEncoderSupported(AudioEncoder.aacLc);
    } catch (_) {
      return false;
    }
  }

  /// Fordert die Berechtigung an und startet die Aufnahme.
  /// Wirft [RecorderException] mit verständlicher Meldung.
  Future<void> start() async {
    _cancelled = false;
    final granted = await hasPermission();
    if (!granted) {
      throw const RecorderException(
        'Mikrofonzugriff abgelehnt. Erlauben Sie den Zugriff in den '
        'Systemeinstellungen und versuchen Sie es erneut.',
        RecorderErrorKind.denied,
      );
    }
    if (!await isEncoderSupported()) {
      throw const RecorderException(
        'Dieses Gerät unterstützt keine Audioaufnahme. Geben Sie eine '
        'Frage über die Texteingabe ein.',
        RecorderErrorKind.unsupported,
      );
    }
    final dir = await getTemporaryDirectory();
    final file = File(
      '${dir.path}/css_voice_${DateTime.now().microsecondsSinceEpoch}'
      '.${AudioConfig.recordFileExtension}',
    );
    _file = file;
    try {
      await _recorder.start(
        const RecordConfig(
          encoder: AudioEncoder.aacLc,
          sampleRate: AudioConfig.sampleRate,
          numChannels: 1,
          echoCancel: true,
          noiseSuppress: true,
          autoGain: true,
        ),
        path: file.path,
      );
    } catch (error) {
      await _deleteQuietly(file);
      throw RecorderException(_mapError(error), RecorderErrorKind.generic);
    }
    // Pegel für die Sprachwolke; Stille nur als Hinweis, nie als Abbruch.
    _silenceTimer = Timer(
      const Duration(seconds: AudioConfig.silenceNoticeSeconds),
      () => onSilence?.call(),
    );
    _amplitudeSub = _recorder
        .onAmplitudeChanged(const Duration(milliseconds: 90))
        .listen((amp) {
          // current: ca. -160 (Stille) bis 0 dBFS.
          final level = ((amp.current + 50) / 50).clamp(0.0, 1.0);
          onLevel?.call(level);
          if (amp.current > -45) {
            _silenceTimer?.cancel();
            _silenceTimer = Timer(
              const Duration(seconds: AudioConfig.silenceNoticeSeconds),
              () => onSilence?.call(),
            );
          }
        }, onError: (_) {});
    _maxTimer = Timer(
      const Duration(seconds: AudioConfig.maxRecordingSeconds),
      () => onLimit?.call(),
    );
  }

  /// Stoppt und liefert die Container-Bytes; Temp-Datei wird gelöscht.
  Future<RecordedAudio?> stop() async {
    _teardownTimers();
    String? path;
    try {
      path = await _recorder.stop();
    } catch (_) {
      path = _file?.path;
    }
    final file = _file;
    _file = null;
    if (_cancelled || path == null || file == null) {
      if (file != null) await _deleteQuietly(file);
      return null;
    }
    try {
      final bytes = await file.readAsBytes();
      // Kaputte/leere Aufnahme nie senden: Im iOS-Simulator ohne
      // Mikrofonsignal schreibt AVAudioRecorder nur den ftyp-Header
      // (28 Bytes, keine Audioframes, kein moov-Atom). Der Server kann
      // das nicht dekodieren (PyAV InvalidData) – lokal verwerfen.
      // Echte Aufnahmen liegen selbst bei <1 s Stille über 2 KB
      // (AAC ≥16 kbit/s plus Container).
      if (bytes.length < 2048) return null;
      return RecordedAudio(bytes: bytes, mimeType: AudioConfig.recordMimeType);
    } finally {
      await _deleteQuietly(file);
    }
  }

  /// Verwirft die laufende Aufnahme und löscht die Temp-Datei.
  Future<void> cancel() async {
    _cancelled = true;
    _teardownTimers();
    try {
      if (await _recorder.isRecording()) await _recorder.cancel();
    } catch (_) {
      // Gerät bereits getrennt: Temp-Datei unten trotzdem löschen.
    }
    final file = _file;
    _file = null;
    if (file != null) await _deleteQuietly(file);
    onLevel?.call(0);
  }

  String _mapError(Object error) {
    final text = error.toString().toLowerCase();
    if (text.contains('permission') || text.contains('denied')) {
      return 'Mikrofonzugriff abgelehnt. Erlauben Sie den Zugriff in den '
          'Systemeinstellungen und versuchen Sie es erneut.';
    }
    if (text.contains('notfound') || text.contains('no microphone')) {
      return 'Kein Mikrofon gefunden. Verbinden Sie ein Mikrofon und '
          'versuchen Sie es erneut.';
    }
    return 'Die Audioaufnahme konnte nicht gestartet werden. Bitte erneut '
        'versuchen oder die Texteingabe nutzen.';
  }

  void _teardownTimers() {
    _maxTimer?.cancel();
    _maxTimer = null;
    _silenceTimer?.cancel();
    _silenceTimer = null;
    unawaited(_amplitudeSub?.cancel());
    _amplitudeSub = null;
  }

  Future<void> dispose() async {
    await cancel();
    await _recorder.dispose();
  }
}

Future<void> _deleteQuietly(File file) async {
  try {
    if (await file.exists()) await file.delete();
  } catch (_) {
    // Aufräumen darf die Bedienung nie blockieren.
  }
}

void unawaited(Future<void>? future) {
  future?.catchError((_) {});
}
