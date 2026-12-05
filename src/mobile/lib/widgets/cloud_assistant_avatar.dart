/// 3D-Avatar «CSS-Bot» – dasselbe GLB wie die Webapp.
///
/// Web-Vertrag (src/web/app/CloudAssistantAvatar.tsx,
/// src/web/public/models/README.md): optimierte Datei
/// `CloudAssistant_talking.web.glb` (meshopt + WebP, 1 Mesh, keine Morph
/// Targets, Front +Z, um den Ursprung zentriert). Die Webapp lädt sie mit
/// three.js (Kamera [0, 0.15, 4.2], fov 34, RoomEnvironment 0.45) und
/// zeichnet den Mund als Display-Pixel (`displayMouth.ts`, Cyan #55F6FE,
/// Ruhe = Lächeln, Öffnung folgt dem Wiedergabepegel × 1.9).
///
/// Mobile setzt das mit `model_viewer_plus` (model-viewer im WKWebView)
/// um: gleiche Datei aus `assets/models/`, feste Front-Kamera
/// (cameraControls aus, fov 34°), schwebende Idle-Bewegung wie im Web
/// (y = sin(t·1.15)·0.045, breathe 1 + sin(t·1.15)·0.012, dazu beim
/// Sprechen ein Puls mit dem Pegel). Der Display-Mund wird als
/// Flutter-Overlay in gleicher Farbe/Logik über das Display gelegt,
/// weil model-viewer den Web-Shader (`displayMouth.ts`) nicht ausführt;
/// ohne Overlay bliebe die Mundfläche leer (Textur ohne gemalten Mund).
/// Blinzeln (Web: Pixel-Lider im Shader) hat kein Overlay-Äquivalent und
/// entfällt mobil – die Augen bleiben wie in der Textur statisch.
///
/// Meshopt: Das Web-GLB verlangt EXT_meshopt_compression (Pflicht-
/// Erweiterung). Das gebündelte model-viewer lädt seinen Decoder nur von
/// der Seite angegebenen Ort; ohne Angabe bleibt die Ansicht leer.
/// Deshalb reist der Decoder der Webapp (meshoptimizer 1.3) als Asset
/// `assets/js/meshopt_decoder.js` mit und wird per `relatedJs` vor dem
/// Modell gesetzt – kein CDN, offline lauffähig. Meldet model-viewer
/// trotzdem einen Ladefehler, fällt die Bühne auf [VoiceCloud] zurück.
///
/// Fällt die 3D-Ansicht aus (Testumgebung ohne WebView-Plattform oder
/// `useModelViewer: false`), rendert die prozedurale [VoiceCloud] mit
/// gleicher Pegel-/Mundlogik weiter – die Bühne bleibt nie leer.
library;

import 'dart:io' show Platform;
import 'dart:math' as math;

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:model_viewer_plus/model_viewer_plus.dart';

import '../state/conversation_controller.dart';
import 'voice_cloud.dart';

/// Asset-Pfad des Web-Modells (byte-identisch zu
/// `src/web/public/models/CloudAssistant_talking.web.glb`).
const cloudAssistantModelAsset = 'assets/models/CloudAssistant_talking.web.glb';

/// Display-Mund-Farbe wie `displayMouth.ts` (MOUTH_COLOR).
const _mouthColor = Color(0xFF55F6FE);
const _tealDeep = Color(0xFF0D4F63);
const _tealBright = Color(0xFF128A80);
const _rust = Color(0xFFA83C2A);

/// Ob die Laufzeit eine echte WebView-Plattform hat. In `flutter test`
/// (FLUTTER_TEST) und auf dem Web gibt es kein WKWebView – dort greift
/// der VoiceCloud-Rückfall, damit Widget-Tests ohne Platform-View laufen.
bool get _hasWebViewPlatform {
  if (kIsWeb) return false;
  try {
    if (Platform.environment.containsKey('FLUTTER_TEST')) return false;
  } catch (_) {
    // Plattform ohne dart:io-Umgebung: ModelViewer versuchen.
  }
  return true;
}

class CloudAssistantAvatar extends StatefulWidget {
  const CloudAssistantAvatar({
    super.key,
    required this.phase,
    required this.level,
    required this.playbackLevel,
    required this.reducedMotion,
    this.size = 260,
    this.useModelViewer = true,
  });

  final VoicePhase phase;

  /// Mikrofonpegel 0..1 (nur beim Zuhören aktiv).
  final double level;

  /// Wiedergabepegel 0..1 – steuert die Mundöffnung beim Sprechen.
  final double playbackLevel;
  final bool reducedMotion;

  /// Kantenlänge der quadratischen Bühne (Web: clamp(230px, 36vh, 330px)).
  final double size;

  /// Für Tests/Notfall abschaltbar; Standard: echtes GLB zeigen.
  final bool useModelViewer;

  @override
  State<CloudAssistantAvatar> createState() => _CloudAssistantAvatarState();
}

class _CloudAssistantAvatarState extends State<CloudAssistantAvatar>
    with SingleTickerProviderStateMixin {
  // Langsame Uhr für Schweben/Atmen (Web: clock.getElapsedTime()).
  late final AnimationController _clock = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 12),
  );

  /// Meshopt-Decoder-Quelltext (Asset); null, solange er lädt/fehlt.
  String? _decoderJs;

  /// model-viewer meldete einen Ladefehler → VoiceCloud-Rückfall.
  bool _modelFailed = false;

  @override
  void initState() {
    super.initState();
    if (!widget.reducedMotion) _clock.repeat();
    if (widget.useModelViewer && _hasWebViewPlatform) {
      rootBundle
          .loadString('assets/js/meshopt_decoder.js')
          .then((js) {
            if (mounted) setState(() => _decoderJs = js);
          })
          .catchError((_) {
            if (mounted) setState(() => _modelFailed = true);
          });
    }
  }

  /// Skript vor dem Modell: Decoder global setzen (Ort als leeres
  /// data:-Skript, der Decoder steht schon inline) + Fehler an Dart melden.
  String get _relatedJs =>
      'self.ModelViewerElement = self.ModelViewerElement || {};\n'
      'self.ModelViewerElement.meshoptDecoderLocation = '
      '"data:text/javascript,";\n'
      '${_decoderJs ?? ''}\n'
      'var cssEl = document.querySelector("model-viewer");\n'
      'if (cssEl) {\n'
      '  cssEl.addEventListener("error", function () {\n'
      '    try { CssAvatar.postMessage("error"); } catch (e) {}\n'
      '  });\n'
      '}\n';

  @override
  void didUpdateWidget(CloudAssistantAvatar old) {
    super.didUpdateWidget(old);
    if (widget.reducedMotion && _clock.isAnimating) {
      _clock.stop();
    } else if (!widget.reducedMotion && !_clock.isAnimating) {
      _clock.repeat();
    }
  }

  @override
  void dispose() {
    _clock.dispose();
    super.dispose();
  }

  bool get _speaking => widget.phase == VoicePhase.speaking;

  /// Mundöffnung 0..1 wie im Web: Pegel × LIP_SYNC_GAIN (1.9), geglättet
  /// wirkt der Pegel selbst (audio_player_service liefert die Hüllkurve).
  double get _openness => _speaking
      ? (widget.playbackLevel.clamp(0.0, 1.0) * 1.9).clamp(0.0, 1.0)
      : 0.0;

  @override
  Widget build(BuildContext context) {
    final showModel =
        widget.useModelViewer &&
        _hasWebViewPlatform &&
        _decoderJs != null &&
        !_modelFailed;
    final label = _speaking
        ? '3D-Assistent spricht gerade'
        : '3D-Assistent ist bereit';
    return Semantics(
      label: label,
      image: true,
      child: SizedBox.square(
        dimension: widget.size,
        child: AnimatedBuilder(
          animation: _clock,
          builder: (context, child) {
            // Idle-Bewegung wie ModelScene (Web): Schweben + Atmen,
            // aus bei reduzierter Bewegung. RotY (sin·0.06 rad) wird
            // mobil als leichte horizontale Schwenkung angenähert.
            final t = widget.reducedMotion
                ? 0.0
                : _clock.value * 12; // Sekunden
            final dy = widget.reducedMotion
                ? 0.0
                : math.sin(t * 1.15) * widget.size * 0.028;
            final dx = widget.reducedMotion
                ? 0.0
                : math.sin(t * 0.45) * widget.size * 0.008;
            var scale = widget.reducedMotion
                ? 1.0
                : 1 + math.sin(t * 1.15) * 0.012;
            if (_speaking) scale += _openness * 0.02;
            return Transform.translate(
              offset: Offset(dx, dy),
              child: Transform.scale(scale: scale, child: child),
            );
          },
          child: Stack(
            fit: StackFit.expand,
            children: [
              // Weicher Halo hinter dem Kopf (wie VoiceCloud/Web-Bühne).
              CustomPaint(painter: _HaloPainter(phase: widget.phase)),
              if (showModel)
                ModelViewer(
                  src: cloudAssistantModelAsset,
                  alt: 'CSS-Bot, schwebender 3D-Kopf mit Display-Gesicht',
                  backgroundColor: Colors.transparent,
                  // Feste Front wie Web-Kamera; keine Nutzer-Rotation,
                  // damit das Mund-Overlay deckungsgleich bleibt.
                  cameraControls: false,
                  disableZoom: true,
                  disablePan: true,
                  disableTap: true,
                  touchAction: TouchAction.none,
                  autoRotate: false,
                  ar: false,
                  loading: Loading.eager,
                  reveal: Reveal.auto,
                  cameraOrbit: '0deg 78deg 105%',
                  cameraTarget: '0m 0.02m 0m',
                  fieldOfView: '34deg',
                  minFieldOfView: '34deg',
                  maxFieldOfView: '34deg',
                  shadowIntensity: 0,
                  exposure: 1,
                  interactionPrompt: InteractionPrompt.none,
                  debugLogging: false,
                  relatedJs: _relatedJs,
                  javascriptChannels: {
                    JavascriptChannel(
                      'CssAvatar',
                      onMessageReceived: (message) {
                        if (message.message.contains('error') && mounted) {
                          setState(() => _modelFailed = true);
                        }
                      },
                    ),
                  },
                )
              else
                VoiceCloud(
                  phase: widget.phase,
                  level: widget.level,
                  playbackLevel: widget.playbackLevel,
                  reducedMotion: widget.reducedMotion,
                  size: widget.size,
                ),
              // Display-Mund (nur über dem GLB; VoiceCloud zeichnet ihren
              // eigenen Mund). Position: Modell-Mundfläche x −0.26…0.26,
              // y −0.45…−0.24 bei Front-Kamera → ca. 74 % Bühnenhöhe.
              if (showModel)
                CustomPaint(painter: _DisplayMouthPainter(openness: _openness)),
            ],
          ),
        ),
      ),
    );
  }
}

/// Leuchtender Halo hinter dem Modell, Farbe nach Phase (wie VoiceCloud).
class _HaloPainter extends CustomPainter {
  _HaloPainter({required this.phase});

  final VoicePhase phase;

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final color = switch (phase) {
      VoicePhase.listening => _rust,
      VoicePhase.error => _rust,
      VoicePhase.speaking => _tealBright,
      VoicePhase.thinking => const Color(0xFF0B6E6A),
      _ => _tealDeep,
    };
    final paint = Paint()
      ..shader =
          RadialGradient(
            colors: [color.withValues(alpha: 0.16), color.withValues(alpha: 0)],
          ).createShader(
            Rect.fromCircle(center: center, radius: size.width * 0.52),
          );
    canvas.drawCircle(center, size.width * 0.52, paint);
  }

  @override
  bool shouldRepaint(_HaloPainter old) => old.phase != phase;
}

/// Display-Mund als Pixel-Overlay: Ruhe-Lächeln, Öffnung folgt dem Pegel
/// (Form wie `drawMouth` in displayMouth.ts: Lächeln → Linse/Oval).
class _DisplayMouthPainter extends CustomPainter {
  _DisplayMouthPainter({required this.openness});

  final double openness;

  @override
  void paint(Canvas canvas, Size size) {
    final o = openness.clamp(0.0, 1.0);
    // Mundzentrum relativ zur Bühne (Front-Kamera, Kopf zentriert).
    // Am Simulator-Screenshot ausgerichtet: Augen ~0.60, Mundfläche
    // (dunkle ERASE-Fläche des Modells) ~0.74 der Bühnenhöhe.
    final cx = size.width * 0.5;
    final cy = size.height * 0.74;
    final halfWidth = size.width * 0.105 * (1 - 0.08 * o);
    final glow = Paint()
      ..color = _mouthColor.withValues(alpha: 0.35)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8);

    if (o < 0.12) {
      // Ruhe: gefülltes Lächeln wie drawMouth (Web, Öffnung 0) –
      // Banane: Oberkante nur leicht, Unterkante stark nach unten gebogen.
      final halfHeight = size.height * 0.02;
      final path = Path()
        ..moveTo(cx - halfWidth, cy)
        ..quadraticBezierTo(cx, cy + halfHeight * 0.2, cx + halfWidth, cy)
        ..quadraticBezierTo(cx, cy + halfHeight * 2.4, cx - halfWidth, cy)
        ..close();
      canvas.drawPath(path, glow);
      canvas.drawPath(path, Paint()..color = _mouthColor);
      return;
    }
    // Sprechen: gefüllte Linse, Höhe folgt der Öffnung.
    final halfHeight = size.height * (0.012 + o * 0.052);
    final path = Path()
      ..moveTo(cx - halfWidth, cy)
      ..quadraticBezierTo(cx, cy - halfHeight * 1.7, cx + halfWidth, cy)
      ..quadraticBezierTo(cx, cy + halfHeight * 1.7, cx - halfWidth, cy)
      ..close();
    canvas.drawPath(path, glow);
    canvas.drawPath(path, Paint()..color = _mouthColor);
  }

  @override
  bool shouldRepaint(_DisplayMouthPainter old) => old.openness != openness;
}
