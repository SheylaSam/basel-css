/// Organische, leuchtende Sprachwolke, an den tatsächlichen
/// Gesprächszustand und an Mikrofon-/Wiedergabepegel gekoppelt.
///
/// Das Maul ist ein Display-Element (Höhe folgt dem Wiedergabepegel),
/// wie im Web (displayMouth.ts). Bei reduzierter Bewegung statisch.
library;

import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../state/conversation_controller.dart';

class VoiceCloud extends StatefulWidget {
  const VoiceCloud({
    super.key,
    required this.phase,
    required this.level,
    required this.playbackLevel,
    required this.reducedMotion,
    this.size = 230,
  });

  final VoicePhase phase;
  final double level;
  final double playbackLevel;
  final bool reducedMotion;

  /// Kantenlänge; auf kleinen Bildschirmen kleiner, damit nichts überläuft.
  final double size;

  @override
  State<VoiceCloud> createState() => _VoiceCloudState();
}

class _VoiceCloudState extends State<VoiceCloud>
    with SingleTickerProviderStateMixin {
  late final AnimationController _breathe = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 4),
  );

  @override
  void initState() {
    super.initState();
    if (!widget.reducedMotion) _breathe.repeat(reverse: true);
  }

  @override
  void didUpdateWidget(VoiceCloud old) {
    super.didUpdateWidget(old);
    if (widget.reducedMotion && _breathe.isAnimating) {
      _breathe.stop();
    } else if (!widget.reducedMotion && !_breathe.isAnimating) {
      _breathe.repeat(reverse: true);
    }
  }

  @override
  void dispose() {
    _breathe.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final activeLevel = widget.phase == VoicePhase.listening
        ? widget.level
        : widget.phase == VoicePhase.speaking
        ? widget.playbackLevel
        : 0.0;
    return Semantics(
      label: phaseLabels[widget.phase],
      child: AnimatedBuilder(
        animation: _breathe,
        builder: (context, _) {
          final breathe = widget.reducedMotion ? 0.0 : _breathe.value;
          return CustomPaint(
            painter: _CloudPainter(
              phase: widget.phase,
              level: activeLevel.clamp(0.0, 1.0),
              breathe: breathe,
            ),
            size: Size.square(widget.size),
          );
        },
      ),
    );
  }
}

class _CloudPainter extends CustomPainter {
  _CloudPainter({
    required this.phase,
    required this.level,
    required this.breathe,
  });

  final VoicePhase phase;
  final double level;
  final double breathe;

  static const _tealDeep = Color(0xFF0D4F63);
  static const _teal = Color(0xFF0B6E6A);
  static const _tealBright = Color(0xFF128A80);
  static const _rust = Color(0xFFA83C2A);

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final pulse = 1 + level * 0.12 + breathe * 0.03;
    final baseRadius = size.width * 0.30 * pulse;

    final glowColor = switch (phase) {
      VoicePhase.listening => _rust,
      VoicePhase.error => _rust,
      VoicePhase.speaking => _tealBright,
      VoicePhase.thinking => _teal,
      _ => _tealDeep,
    };

    // Leuchtender Halo.
    final halo = Paint()
      ..shader =
          RadialGradient(
            colors: [
              glowColor.withValues(alpha: 0.35 + level * 0.25),
              glowColor.withValues(alpha: 0),
            ],
          ).createShader(
            Rect.fromCircle(center: center, radius: size.width * 0.52),
          );
    canvas.drawCircle(center, size.width * 0.52, halo);

    // Organische Wolke aus überlappenden Kreisen.
    final cloudPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [_tealBright, _tealDeep],
      ).createShader(Rect.fromCircle(center: center, radius: baseRadius * 1.6));
    final blobs = <(double angle, double distance, double radius)>[
      (0, 0, 1.0),
      (-0.7, 0.55, 0.72),
      (0.8, 0.58, 0.68),
      (-1.9, 0.5, 0.6),
      (2.0, 0.52, 0.62),
      (math.pi / 2, 0.42, 0.66),
      (-math.pi / 2, 0.40, 0.7),
    ];
    for (final (angle, distance, radius) in blobs) {
      final wobble = 1 + math.sin(breathe * math.pi * 2 + angle * 2) * 0.05;
      final offset = Offset(
        center.dx + math.cos(angle) * baseRadius * distance,
        center.dy + math.sin(angle) * baseRadius * distance * 0.82,
      );
      canvas.drawCircle(offset, baseRadius * radius * wobble, cloudPaint);
    }

    // Gesicht: Augen.
    final facePaint = Paint()..color = Colors.white;
    final eyeY = center.dy - baseRadius * 0.12;
    final eyeDx = baseRadius * 0.34;
    final eyeR = baseRadius * 0.075;
    canvas.drawCircle(Offset(center.dx - eyeDx, eyeY), eyeR, facePaint);
    canvas.drawCircle(Offset(center.dx + eyeDx, eyeY), eyeR, facePaint);

    // Display-Mund: Lächeln im Ruhezustand, Höhe folgt Pegel beim Sprechen,
    // Wellenlinie beim Zuhören, Fokuspunkt beim Nachdenken.
    final mouthPaint = Paint()
      ..color = Colors.white
      ..style = PaintingStyle.stroke
      ..strokeWidth = math.max(3, baseRadius * 0.06)
      ..strokeCap = StrokeCap.round;
    final mouthY = center.dy + baseRadius * 0.28;
    switch (phase) {
      case VoicePhase.speaking:
        final open = 2 + level * baseRadius * 0.30;
        canvas.drawOval(
          Rect.fromCenter(
            center: Offset(center.dx, mouthY),
            width: baseRadius * 0.42,
            height: open * 2,
          ),
          Paint()..color = Colors.white,
        );
      case VoicePhase.listening:
        final path = Path();
        const points = 5;
        for (var i = 0; i < points; i++) {
          final x = center.dx + (i - (points - 1) / 2) * baseRadius * 0.16;
          final h = (i.isEven ? 0.10 : 0.22) * baseRadius * (0.5 + level);
          if (i == 0) {
            path.moveTo(x, mouthY - h);
          }
          path.lineTo(x, mouthY - h);
          path.lineTo(x, mouthY + h);
        }
        canvas.drawPath(path, mouthPaint);
      case VoicePhase.thinking:
        canvas.drawCircle(Offset(center.dx, mouthY), eyeR * 0.9, facePaint);
      default:
        final rect = Rect.fromCenter(
          center: Offset(center.dx, mouthY - baseRadius * 0.10),
          width: baseRadius * 0.52,
          height: baseRadius * 0.36,
        );
        canvas.drawArc(rect, 0.15 * math.pi, 0.7 * math.pi, false, mouthPaint);
    }
  }

  @override
  bool shouldRepaint(_CloudPainter old) =>
      old.phase != phase || old.level != level || old.breathe != breathe;
}
