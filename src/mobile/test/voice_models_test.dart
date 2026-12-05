import 'dart:convert';

import 'package:css_voice/config/backend_config.dart';
import 'package:css_voice/models/voice_models.dart';
import 'package:css_voice/services/audio_player_service.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('BackendConfig', () {
    test('leitet HTTP- und WS-URLs ab', () {
      final config = BackendConfig('http://10.0.2.2:8765');
      expect(config.healthUri.toString(), 'http://10.0.2.2:8765/voice/health');
      expect(config.webSocketUri.toString(), 'ws://10.0.2.2:8765/voice/ws');
    });

    test('HTTPS wird zu WSS', () {
      final config = BackendConfig('https://voice.example.ch');
      expect(config.webSocketUri.scheme, 'wss');
      expect(config.isSecure, isTrue);
    });

    test('ws-Eingabe wird normalisiert, Slash entfernt', () {
      final config = BackendConfig('ws://127.0.0.1:8765/');
      expect(config.webSocketUri.toString(), 'ws://127.0.0.1:8765/voice/ws');
    });

    test('ungültiges Schema wirft', () {
      expect(() => BackendConfig('ftp://x'), throwsFormatException);
    });
  });

  group('Envelope/Events', () {
    test('conversation.ready mit Dialektstimmen', () {
      final env = Envelope.fromJsonString(
        jsonEncode({
          'id': 1,
          'turn': 0,
          'event': {
            'type': 'conversation.ready',
            'capabilities': {
              'mock': false,
              'asr': true,
              'tts': true,
              'streaming': false,
              'text': true,
              'dialectVoices': ['bs'],
            },
          },
        }),
      );
      expect(env?.event, isA<ConversationReady>());
      final caps = (env!.event as ConversationReady).capabilities;
      expect(caps.supportsText, isTrue);
      expect(caps.dialectVoices, ['bs']);
    });

    test('assistant.text mit Quellen, Kontakten, Rechenweg, Dialekt', () {
      final event = parseVoiceEvent({
        'type': 'assistant.text',
        'text': 'Antwort',
        'behavior': 'antwort',
        'sources': [
          {'label': 'Quelle', 'url': 'https://example.org/q'},
        ],
        'contacts': [
          {'label': 'Beratung', 'url': 'tel:+41844277277', 'detail': '24h'},
        ],
        'dialectText': 'Dialäkt',
        'dialect': 'vs',
        'dialectSource': 'reviewed',
        'calculation': {
          'bill': 1200.0,
          'deductible': 2500.0,
          'deductibleBefore': 0.0,
          'fromDeductible': 1200.0,
          'coPay': 0.0,
          'youPay': 1200.0,
          'insurerPays': 0.0,
          'deductibleLeft': 1300.0,
          'coPayLeft': 700.0,
          'coPayCap': 700.0,
          'capReached': false,
        },
        'unbekanntesFeld': {'darf': 'nicht abstürzen'},
      });
      expect(event, isA<AssistantText>());
      final text = event! as AssistantText;
      expect(text.sources.single.link, 'https://example.org/q');
      expect(text.contacts.single.detail, '24h');
      expect(text.calculation?.youPay, 1200.0);
    });

    test('unplausibler Rechenweg wird verworfen', () {
      final event = parseVoiceEvent({
        'type': 'assistant.text',
        'text': 'x',
        'calculation': {'bill': 10.0, 'youPay': 99.0},
      });
      expect((event! as AssistantText).calculation, isNull);
    });

    test('assistant.audio Base64 wird dekodiert, Nicht-Audio verworfen', () {
      final ok = parseVoiceEvent({
        'type': 'assistant.audio',
        'base64': base64Encode([1, 2, 3]),
        'format': 'audio/wav',
      });
      expect((ok! as AssistantAudio).bytes, [1, 2, 3]);
      expect(
        parseVoiceEvent({
          'type': 'assistant.audio',
          'base64': '!!!',
          'format': 'text/html',
        }),
        isNull,
      );
    });

    test('recoverable-Fehler und unbekannte Typen', () {
      final error = parseVoiceEvent({
        'type': 'conversation.error',
        'message': 'ausgelastet',
        'recoverable': true,
      });
      expect((error! as ConversationError).recoverable, isTrue);
      expect(parseVoiceEvent({'type': 'unbekannt'}), isNull);
      expect(parseVoiceEvent({'type': 'assistant.text'}), isNull);
      expect(parseVoiceEvent('kein-map'), isNull);
    });

    test('safeLink lässt nur http/https/tel zu', () {
      expect(safeLink('https://a.ch'), 'https://a.ch');
      expect(safeLink('javascript:alert(1)'), isNull);
      expect(safeLink(null), isNull);
    });
  });

  group('wavEnvelope', () {
    test('berechnet RMS aus PCM16', () {
      final bytes = _makeWav(List.filled(1600, 16000));
      final envelope = wavEnvelope(bytes);
      expect(envelope, isNotEmpty);
      expect(envelope.first, greaterThan(0.5));
    });

    test('Nicht-WAV ergibt leer', () {
      expect(wavEnvelope([1, 2, 3]), isEmpty);
    });
  });
}

List<int> _makeWav(List<int> samples, {int sampleRate = 16000}) {
  final data = <int>[];
  void addString(String s) => data.addAll(s.codeUnits);
  void addU32(int v) => data.addAll([
    v & 0xff,
    (v >> 8) & 0xff,
    (v >> 16) & 0xff,
    (v >> 24) & 0xff,
  ]);
  void addU16(int v) => data.addAll([v & 0xff, (v >> 8) & 0xff]);
  final dataBytes = samples.length * 2;
  addString('RIFF');
  addU32(36 + dataBytes);
  addString('WAVE');
  addString('fmt ');
  addU32(16);
  addU16(1);
  addU16(1);
  addU32(sampleRate);
  addU32(sampleRate * 2);
  addU16(2);
  addU16(16);
  addString('data');
  addU32(dataBytes);
  for (final s in samples) {
    addU16(s & 0xffff);
  }
  return data;
}
