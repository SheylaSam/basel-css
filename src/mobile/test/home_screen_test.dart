import 'package:css_voice/config/backend_config.dart';
import 'package:css_voice/screens/home_screen.dart';
import 'package:css_voice/services/audio_player_service.dart';
import 'package:css_voice/services/audio_recorder_service.dart';
import 'package:css_voice/services/voice_socket_service.dart';
import 'package:css_voice/state/conversation_controller.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('Startansicht zeigt Produkt, KI-Hinweis und Mikrofonbutton', (
    tester,
  ) async {
    final backend = BackendConfig('http://127.0.0.1:8765');
    final controller = ConversationController(
      socket: VoiceSocketService(backend: backend),
      recorder: AudioRecorderService(),
      player: AudioPlayerService(),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      MaterialApp(
        home: HomeScreen(controller: controller, backend: backend),
      ),
    );

    expect(find.text('CSS Voice'), findsOneWidget);
    expect(find.text('KI-Assistent · Demo'), findsOneWidget);
    expect(find.text('Gespräch beginnen'), findsOneWidget);
    expect(find.text('Gesprächsverlauf'), findsOneWidget);
    expect(find.text('Antwort vorlesen'), findsOneWidget);
  });
}
