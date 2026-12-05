/// CSS Voice – mobiler Client für den lokalen Python-Sprachserver.
///
/// Kein API-Schlüssel im Client. Backend über
/// --dart-define=BACKEND_URL=... (siehe README.md).
library;

import 'package:flutter/material.dart';

import 'config/app_config.dart';
import 'config/backend_config.dart';
import 'screens/home_screen.dart';
import 'services/audio_player_service.dart';
import 'services/audio_recorder_service.dart';
import 'services/voice_socket_service.dart';
import 'state/conversation_controller.dart';

void main() {
  runApp(const CssVoiceApp());
}

class CssVoiceApp extends StatefulWidget {
  const CssVoiceApp({super.key});

  @override
  State<CssVoiceApp> createState() => _CssVoiceAppState();
}

class _CssVoiceAppState extends State<CssVoiceApp> {
  BackendConfig? _backend;
  ConversationController? _controller;
  String? _configError;

  @override
  void initState() {
    super.initState();
    try {
      final backend = BackendConfig();
      _backend = backend;
      _controller = ConversationController(
        socket: VoiceSocketService(backend: backend),
        recorder: AudioRecorderService(),
        player: AudioPlayerService(),
      );
    } on FormatException catch (e) {
      _configError = e.message;
    }
  }

  @override
  void dispose() {
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '${AppConfig.productName} · ${AppConfig.productClaim}',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF0D4F63),
          surface: const Color(0xFFECF2F3),
        ),
        scaffoldBackgroundColor: const Color(0xFFECF2F3),
        useMaterial3: true,
      ),
      home: _configError != null
          ? Scaffold(
              body: SafeArea(
                child: Center(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Text(
                      'BACKEND_URL ungültig: $_configError\n'
                      'Beispiel: flutter run '
                      '--dart-define=BACKEND_URL=http://10.0.2.2:8765',
                      textAlign: TextAlign.center,
                    ),
                  ),
                ),
              ),
            )
          : HomeScreen(controller: _controller!, backend: _backend!),
    );
  }
}
