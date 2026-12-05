/// Plattformneutraler WebSocket-Transport zum Python-Sprachserver.
///
/// Spiegelt die WebSocketAdapter-Logik aus src/web/app/adapters.ts:
/// Hülle {id, turn, event}, doppelte IDs und verspätete Turns werden
/// ignoriert, Turn-IDs steigen streng monoton, kein stiller Reconnect.
/// Jede App-Instanz öffnet ihre eigene Sitzung (eigener Verlauf serverseitig).
library;

import 'dart:async';
import 'dart:convert';

import 'package:web_socket_channel/web_socket_channel.dart';

import '../config/backend_config.dart';
import '../models/voice_models.dart';

typedef ChannelFactory = WebSocketChannel Function(Uri uri);

class VoiceSocketService {
  VoiceSocketService({required this.backend, ChannelFactory? channelFactory})
    : _channelFactory = channelFactory ?? WebSocketChannel.connect;

  final BackendConfig backend;
  final ChannelFactory _channelFactory;

  final _events = StreamController<VoiceEvent>.broadcast();
  Stream<VoiceEvent> get events => _events.stream;

  WebSocketChannel? _channel;
  StreamSubscription<dynamic>? _subscription;
  Completer<void>? _readyCompleter;
  Timer? _startTimer;
  Timer? _turnTimer;

  int _turn = 0;
  int _lastId = -1;
  bool _closed = false;
  bool get isOpen => _channel != null;

  int get currentTurn => _turn;

  Future<void> startConversation(String language) {
    _closed = false;
    _lastId = -1;
    _turn = 0;
    final completer = Completer<void>();
    _readyCompleter = completer;
    final channel = _channelFactory(backend.webSocketUri);
    _channel = channel;
    _startTimer = Timer(const Duration(seconds: 12), () {
      if (!completer.isCompleted) {
        completer.completeError(
          TimeoutException(
            'Der Sprachserver antwortet nicht. Starten Sie den lokalen '
            'Server oder prüfen Sie die Backend-URL.',
          ),
        );
      }
      closeConversation();
    });
    _subscription = channel.stream.listen(
      _onData,
      onError: (Object _) {
        if (!completer.isCompleted) {
          completer.completeError(
            Exception(
              'Keine Verbindung zum Sprachserver. Prüfen Sie, ob er läuft.',
            ),
          );
        }
      },
      onDone: _onDone,
      cancelOnError: false,
    );
    channel.ready
        .then((_) {
          if (_closed) return;
          _sendJson({'type': 'conversation.start', 'language': language});
        })
        .catchError((Object _) {
          if (!completer.isCompleted) {
            completer.completeError(
              Exception(
                'Keine Verbindung zum Sprachserver. Prüfen Sie, ob er läuft.',
              ),
            );
          }
        });
    return completer.future;
  }

  void _onData(dynamic data) {
    if (data is! String) return; // Server sendet nur Text-Hüllen.
    final envelope = Envelope.fromJsonString(data);
    if (envelope == null || envelope.id <= _lastId) {
      if (envelope == null) {
        _emit(
          const ConversationError(
            message: 'Der Sprachserver hat ein ungültiges Ereignis geliefert.',
          ),
        );
      }
      return; // Doppelte/verspätete IDs ignorieren.
    }
    _lastId = envelope.id;
    final event = envelope.event;
    if (event is ConversationReady) {
      _startTimer?.cancel();
      _emit(event);
      final completer = _readyCompleter;
      _readyCompleter = null;
      if (completer != null && !completer.isCompleted) completer.complete();
      return;
    }
    if (envelope.turn != _turn) return; // Verspäteten Turn ignorieren.
    if (event is TurnComplete || event is ConversationError) {
      _turnTimer?.cancel();
    }
    _emit(event);
  }

  void _onDone() {
    _startTimer?.cancel();
    _turnTimer?.cancel();
    final completer = _readyCompleter;
    _readyCompleter = null;
    if (completer != null && !completer.isCompleted) {
      completer.completeError(
        Exception('Die Verbindung zum Sprachserver wurde geschlossen.'),
      );
    }
    if (!_closed) {
      _emit(
        const ConversationError(
          message: 'Verbindung unterbrochen. Starten Sie das Gespräch erneut.',
        ),
      );
    }
    _channel = null;
  }

  void _emit(VoiceEvent event) {
    if (!_events.isClosed) _events.add(event);
  }

  void _sendJson(Map<String, Object?> value) {
    final channel = _channel;
    if (channel == null) {
      throw StateError('Die Verbindung zum Sprachserver ist nicht bereit.');
    }
    channel.sink.add(jsonEncode(value));
  }

  /// Neuen Turn beginnen (Sprechknopf-Modus: Server puffert bis audio.end).
  void startListening({
    required String mimeType,
    required bool speak,
    String? dialect,
    bool dialectVoice = false,
  }) {
    _turn++;
    _sendJson({
      'type': 'audio.start',
      'turn': _turn,
      'mimeType': mimeType,
      'speak': speak,
      if (dialect != null && dialect.isNotEmpty) 'dialect': dialect,
      if (dialect != null && dialect.isNotEmpty && dialectVoice)
        'dialectVoice': true,
    });
  }

  /// Binärer Audioframe: Teil eines zusammenhängenden Containers.
  void sendAudioChunk(List<int> chunk) {
    _channel?.sink.add(chunk);
  }

  void stopListening() {
    _sendJson({'type': 'audio.end', 'turn': _turn});
    _armTurnTimeout();
  }

  void sendText(String text, {String? dialect}) {
    _turnTimer?.cancel();
    _turn++;
    _sendJson({
      'type': 'text.query',
      'turn': _turn,
      'text': text,
      if (dialect != null && dialect.isNotEmpty) 'dialect': dialect,
    });
    _armTurnTimeout(isText: true);
  }

  void _armTurnTimeout({bool isText = false}) {
    _turnTimer?.cancel();
    _turnTimer = Timer(const Duration(seconds: 120), () {
      interruptAssistant();
      _emit(
        ConversationError(
          message: isText
              ? 'Die Verarbeitung dauert zu lange. Bitte erneut versuchen.'
              : 'Die Verarbeitung dauert zu lange. Bitte erneut aufnehmen.',
          recoverable: true,
        ),
      );
    });
  }

  /// Invalidiert den laufenden Turn serverseitig und lokal.
  void interruptAssistant() {
    _turnTimer?.cancel();
    _turn++;
    try {
      _sendJson({'type': 'assistant.interrupt', 'turn': _turn});
    } on StateError {
      // Nicht verbunden: lokale Invalidierung genügt.
    }
  }

  void closeConversation() {
    _closed = true;
    _turn++;
    _startTimer?.cancel();
    _turnTimer?.cancel();
    final completer = _readyCompleter;
    _readyCompleter = null;
    if (completer != null && !completer.isCompleted) {
      completer.completeError(Exception('Verbindungsaufbau abgebrochen.'));
    }
    unawaited(_subscription?.cancel());
    _subscription = null;
    unawaited(_channel?.sink.close(1000));
    _channel = null;
  }

  Future<void> dispose() async {
    closeConversation();
    await _events.close();
  }
}

void unawaited(Future<void>? future) {
  future?.catchError((_) {});
}
