/// Gesprächszustand (reine Sitzungslogik über dem Transport).
///
/// Spiegelt src/web/app/useConversation.ts: Phasen, Turn-Verwaltung,
/// recoverable-Fehler ohne Sitzungsverlust, Unterbrechung invalidiert den
/// alten Turn. Inhalte bleiben nur im Arbeitsspeicher dieser Sitzung.
library;

import 'dart:async';

import 'package:flutter/foundation.dart';

import '../config/app_config.dart';
import '../models/voice_models.dart';
import '../services/audio_player_service.dart';
import '../services/audio_recorder_service.dart';
import '../services/voice_socket_service.dart';

enum VoicePhase {
  idle,
  connecting,
  permission,
  listening,
  thinking,
  speaking,
  interrupted,
  error,
}

const phaseLabels = <VoicePhase, String>{
  VoicePhase.idle: 'Bereit',
  VoicePhase.connecting: 'Verbinde …',
  VoicePhase.permission: 'Mikrofon freigeben …',
  VoicePhase.listening: 'Ich höre zu',
  VoicePhase.thinking: 'Ich denke nach',
  VoicePhase.speaking: 'Ich spreche',
  VoicePhase.interrupted: 'Unterbrochen',
  VoicePhase.error: 'Gespräch pausiert',
};

class ConversationTurn {
  ConversationTurn({required this.id, this.dialectRequested = ''});

  final int id;
  String transcript = '';
  bool partial = false;
  String answer = '';
  List<Source> sources = const [];
  List<Contact> contacts = const [];
  String? language;
  String? behavior;
  String? answerDialect;
  String? dialect;
  String? dialectSource;
  Calculation? calculation;
  final String dialectRequested;
  bool failed = false;

  bool get hasContent => transcript.isNotEmpty || answer.isNotEmpty;
}

class ConversationController extends ChangeNotifier {
  ConversationController({
    required this.socket,
    required this.recorder,
    required this.player,
  }) {
    _socketSub = socket.events.listen(_handleEvent);
    _playbackSub = player.states.listen(_handlePlayback);
    _levelSub = player.levels.listen((level) {
      playbackLevel = level;
      notifyListeners();
    });
    recorder.onLevel = (level) {
      this.level = level;
      notifyListeners();
    };
    recorder.onSilence = () {
      if (phase == VoicePhase.listening) {
        notice =
            'Es ist gerade still. Sprechen Sie weiter oder senden Sie '
            'Ihre Aufnahme.';
        notifyListeners();
      }
    };
    recorder.onLimit = () {
      notice = '60 Sekunden erreicht. Die Aufnahme wird gesendet.';
      notifyListeners();
      unawaited(stopListening());
    };
  }

  final VoiceSocketService socket;
  final AudioRecorderService recorder;
  final AudioPlayerService player;

  VoicePhase phase = VoicePhase.idle;
  bool connected = false;
  Capabilities? capabilities;
  final List<ConversationTurn> turns = [];
  String error = '';
  String notice = '';
  double level = 0;
  double playbackLevel = 0;
  String language = 'auto';
  String dialect = '';
  bool speak = AppConfig.speakByDefault;
  bool dialectVoice = false;

  int _turnId = 0;
  int _operation = 0;
  bool _turnFinished = false;
  bool _playbackActive = false;
  StreamSubscription<VoiceEvent>? _socketSub;
  StreamSubscription<PlaybackState>? _playbackSub;
  StreamSubscription<double>? _levelSub;
  bool _disposed = false;

  bool get busy =>
      phase == VoicePhase.connecting || phase == VoicePhase.permission;
  bool get active =>
      phase == VoicePhase.listening ||
      phase == VoicePhase.thinking ||
      phase == VoicePhase.speaking;
  bool get textSupported => capabilities?.supportsText ?? false;
  bool get dialectVoiceAvailable =>
      dialect.isNotEmpty &&
      (capabilities?.dialectVoices.contains(dialect) ?? false);

  void _setPhase(VoicePhase value) {
    phase = value;
    _safeNotify();
  }

  void _safeNotify() {
    if (!_disposed) notifyListeners();
  }

  // -- Verbindung --------------------------------------------------------

  Future<void> _connect() async {
    if (socket.isOpen) return;
    _setPhase(VoicePhase.connecting);
    await socket.startConversation(language);
  }

  // -- Aufnahme (Sprechknopf-Modus) ---------------------------------------

  /// Hauptaktion: verbinden → Berechtigung → aufnehmen. Bei laufender
  /// Wiedergabe/Verarbeitung wird zuerst unterbrochen.
  Future<void> start() async {
    if (busy || phase == VoicePhase.listening) return;
    final operation = ++_operation;
    error = '';
    notice = '';
    await player.stop();
    _playbackActive = false;
    if (socket.isOpen) socket.interruptAssistant();
    try {
      await _connect();
      if (operation != _operation) return;
      _setPhase(VoicePhase.permission);
      await recorder.start();
      if (operation != _operation) {
        await recorder.cancel();
        return;
      }
      _turnId++;
      _turnFinished = false;
      // Offene Turns ohne Transkript als fehlgeschlagen markieren.
      for (final turn in turns) {
        if (turn.transcript.isEmpty && turn.answer.isEmpty) turn.failed = true;
      }
      turns.add(ConversationTurn(id: _turnId, dialectRequested: dialect));
      while (turns.length > AppConfig.maxTurnsInMemory) {
        turns.removeAt(0);
      }
      socket.startListening(
        mimeType: AudioConfig.recordMimeType,
        speak: speak,
        dialect: dialect.isEmpty ? null : dialect,
        dialectVoice: dialectVoice && dialectVoiceAvailable,
      );
      _setPhase(VoicePhase.listening);
    } on RecorderException catch (e) {
      if (operation == _operation) _failTurn(e.message);
    } catch (e) {
      if (operation == _operation) {
        _failTurn(e.toString().replaceFirst('Exception: ', ''));
      }
    }
    _safeNotify();
  }

  Future<void> stopListening() async {
    if (phase != VoicePhase.listening) return;
    final operation = _operation;
    _setPhase(VoicePhase.thinking);
    level = 0;
    final recorded = await recorder.stop();
    if (operation != _operation) return;
    if (recorded == null || recorded.bytes.isEmpty) {
      error =
          'Die Aufnahme enthält kein Audio. Bitte erneut sprechen oder '
          'die Texteingabe nutzen (iOS-Simulator: Mikrofon des Mac in '
          'den Systemeinstellungen für den Simulator freigeben).';
      _markCurrentFailed();
      _setPhase(VoicePhase.error);
      _safeNotify();
      return;
    }
    // Zusammenhängenden Container in Frames senden, dann audio.end.
    const frameSize = 32 * 1024;
    for (var i = 0; i < recorded.bytes.length; i += frameSize) {
      final end = (i + frameSize > recorded.bytes.length)
          ? recorded.bytes.length
          : i + frameSize;
      socket.sendAudioChunk(recorded.bytes.sublist(i, end));
    }
    socket.stopListening();
    _safeNotify();
  }

  // -- Texteingabe --------------------------------------------------------

  Future<bool> sendText(String raw) async {
    final text = raw.trim();
    if (text.isEmpty ||
        text.length > AppConfig.maxTextLength ||
        busy ||
        phase == VoicePhase.listening) {
      return false;
    }
    final operation = ++_operation;
    error = '';
    notice = '';
    await player.stop();
    _playbackActive = false;
    try {
      await _connect();
      if (operation != _operation) return false;
      if (!textSupported) {
        throw Exception(
          'Dieser Sprachserver kennt die Texteingabe noch nicht. Starten '
          'Sie ihn neu oder nutzen Sie das Mikrofon.',
        );
      }
      _turnId++;
      _turnFinished = false;
      final turn = ConversationTurn(id: _turnId, dialectRequested: dialect)
        ..transcript = text;
      turns.add(turn);
      while (turns.length > AppConfig.maxTurnsInMemory) {
        turns.removeAt(0);
      }
      _setPhase(VoicePhase.thinking);
      socket.sendText(text, dialect: dialect.isEmpty ? null : dialect);
      _safeNotify();
      return true;
    } catch (e) {
      if (operation == _operation) {
        error = e.toString().replaceFirst('Exception: ', '');
        _setPhase(VoicePhase.error);
        _safeNotify();
      }
      return false;
    }
  }

  // -- Unterbrechen / Beenden ----------------------------------------------

  /// Stoppt Wiedergabe sofort und invalidiert den alten Turn.
  void interrupt() {
    unawaited(player.stop());
    _playbackActive = false;
    playbackLevel = 0;
    socket.interruptAssistant();
    _setPhase(VoicePhase.interrupted);
    _safeNotify();
  }

  Future<void> end() async {
    _operation++;
    await recorder.cancel();
    await player.stop();
    socket.closeConversation();
    connected = false;
    capabilities = null;
    level = 0;
    playbackLevel = 0;
    _playbackActive = false;
    _setPhase(VoicePhase.idle);
    _safeNotify();
  }

  void clear() {
    unawaited(end());
    turns.clear();
    error = '';
    notice = '';
    _safeNotify();
  }

  /// App wechselt in den Hintergrund: Aufnahme verwerfen, Wiedergabe
  /// stoppen; Verlauf bleibt im Speicher (Server-Sitzung idlet ggf. aus).
  Future<void> onAppBackground() async {
    if (phase == VoicePhase.listening) {
      _operation++;
      await recorder.cancel();
      level = 0;
      _markCurrentFailed();
      _setPhase(VoicePhase.idle);
    }
    if (_playbackActive) {
      await player.stop();
      _playbackActive = false;
      playbackLevel = 0;
      _setPhase(VoicePhase.idle);
    }
    _safeNotify();
  }

  // -- Server-Ereignisse -----------------------------------------------------

  void _handleEvent(VoiceEvent event) {
    switch (event) {
      case ConversationReady(:final capabilities):
        connected = true;
        this.capabilities = capabilities;
        if (!dialectVoiceAvailable) dialectVoice = false;
      case TranscriptEvent(:final text, :final language, :final isFinal):
        _updateTurn((turn) {
          turn.transcript = text;
          turn.language = language ?? turn.language;
          turn.partial = !isFinal;
          turn.failed = false;
        });
      case AssistantStatus():
        // «speaking» folgt erst tatsächlicher Wiedergabe.
        if (!_playbackActive) _setPhase(VoicePhase.thinking);
      case AssistantText(
        :final text,
        :final sources,
        :final contacts,
        :final behavior,
        :final dialectText,
        :final dialect,
        :final dialectSource,
        :final calculation,
      ):
        _updateTurn((turn) {
          turn.answer = text;
          turn.sources = sources;
          turn.contacts = contacts;
          turn.behavior = behavior;
          turn.answerDialect = dialectText;
          turn.dialect = dialect;
          turn.dialectSource = dialectSource;
          turn.calculation = calculation;
        });
      case AssistantAudio(:final bytes, :final format):
        unawaited(player.play(bytes, format: format));
      case AssistantInterrupted():
        break;
      case TurnComplete():
        _turnFinished = true;
        if (!_playbackActive) _setPhase(VoicePhase.idle);
      case ConversationError(:final message, :final recoverable):
        if (recoverable != true) {
          _failSession(message);
        } else {
          unawaited(recorder.cancel());
          level = 0;
          _markCurrentFailed();
          error = message;
          if (!_playbackActive) _setPhase(VoicePhase.error);
        }
    }
    _safeNotify();
  }

  void _handlePlayback(PlaybackState state) {
    switch (state) {
      case PlaybackState.playing:
        _playbackActive = true;
        _setPhase(VoicePhase.speaking);
      case PlaybackState.idle:
        _playbackActive = false;
        playbackLevel = 0;
        if (_turnFinished) _setPhase(VoicePhase.idle);
      case PlaybackState.error:
        _playbackActive = false;
        playbackLevel = 0;
        notice =
            'Audio konnte nicht abgespielt werden. Die Textantwort ist '
            'verfügbar.';
        _setPhase(VoicePhase.idle);
    }
    _safeNotify();
  }

  void _updateTurn(void Function(ConversationTurn) change) {
    for (final turn in turns) {
      if (turn.id == _turnId) change(turn);
    }
  }

  void _markCurrentFailed() {
    for (final turn in turns) {
      if (turn.id == _turnId && turn.transcript.isEmpty) turn.failed = true;
    }
  }

  void _failTurn(String message) {
    _markCurrentFailed();
    error = message;
    _setPhase(VoicePhase.error);
  }

  Future<void> _failSession(String message) async {
    await end();
    for (final turn in turns) {
      if (turn.transcript.isEmpty) turn.failed = true;
    }
    error = message;
    _setPhase(VoicePhase.error);
    _safeNotify();
  }

  // -- Einstellungen ----------------------------------------------------------

  Future<void> setLanguage(String value) async {
    if (language == value) return;
    language = value;
    dialectVoice = false;
    await end();
    turns.clear();
    error = '';
    notice = '';
    _safeNotify();
  }

  void setDialect(String value) {
    dialect = value;
    if (!dialectVoiceAvailable) dialectVoice = false;
    _safeNotify();
  }

  void setSpeak(bool value) {
    speak = value;
    if (!value) dialectVoice = false;
    _safeNotify();
  }

  void setDialectVoice(bool value) {
    dialectVoice = value;
    _safeNotify();
  }

  @override
  void dispose() {
    _disposed = true;
    unawaited(_socketSub?.cancel());
    unawaited(_playbackSub?.cancel());
    unawaited(_levelSub?.cancel());
    unawaited(recorder.dispose());
    unawaited(player.dispose());
    unawaited(socket.dispose());
    super.dispose();
  }
}

void unawaited(Future<dynamic>? future) {
  future?.catchError((_) {});
}
