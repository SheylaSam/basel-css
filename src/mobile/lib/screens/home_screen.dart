/// Hauptansicht wie die Webapp (src/web/app/App.tsx + style.css):
/// Kopfzeile, Bühnen-Karte mit 3D-CSS-Bot (gleiches GLB), Mikrofonbutton
/// und Einstellungen in der Karte, daneben/darunter die Verlaufskarte.
/// Texteingabe bleibt als Rückfall in der Verlaufskarte.
library;

import 'package:flutter/material.dart';

import '../config/app_config.dart';
import '../config/backend_config.dart';
import '../state/conversation_controller.dart';
import '../widgets/cloud_assistant_avatar.dart';
import '../widgets/turn_card.dart';

const examples = <String>[
  'Was ist der Unterschied zwischen Franchise und Selbstbehalt?',
  'Meine Rechnung ist da. Was zahle ich selbst, was übernimmt die '
      'Versicherung?',
  'Welche Franchise soll ich wählen?',
];

// Design-Tokens der Webapp (style.css :root).
const _ink = Color(0xFF132F3E);
const _inkSoft = Color(0xFF47616F);
const _inkFaint = Color(0xFF637B88);
const _teal = Color(0xFF0B6E6A);
const _tealDeep = Color(0xFF0D4F63);
const _tealBright = Color(0xFF128A80);
const _line = Color(0xFFD7E1E5);
const _rust = Color(0xFFA83C2A);

class HomeScreen extends StatefulWidget {
  const HomeScreen({
    super.key,
    required this.controller,
    required this.backend,
  });

  final ConversationController controller;
  final BackendConfig backend;

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> with WidgetsBindingObserver {
  final _textController = TextEditingController();
  final _scrollController = ScrollController();

  ConversationController get c => widget.controller;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    c.addListener(_scrollToEnd);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    c.removeListener(_scrollToEnd);
    _textController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused ||
        state == AppLifecycleState.inactive ||
        state == AppLifecycleState.detached) {
      c.onAppBackground();
    }
  }

  void _scrollToEnd() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.jumpTo(_scrollController.position.maxScrollExtent);
      }
    });
  }

  String get _buttonLabel => switch (c.phase) {
    VoicePhase.listening => 'Aufnahme senden',
    VoicePhase.speaking || VoicePhase.thinking => 'Unterbrechen & sprechen',
    _ when c.busy => 'Bitte kurz warten',
    VoicePhase.error => 'Erneut versuchen',
    _ => c.turns.isEmpty ? 'Gespräch beginnen' : 'Weiter sprechen',
  };

  void _primaryAction() {
    if (c.phase == VoicePhase.listening) {
      c.stopListening();
    } else if (c.phase == VoicePhase.speaking ||
        c.phase == VoicePhase.thinking) {
      c.interrupt();
      c.start();
    } else {
      c.start();
    }
  }

  Future<void> _sendText() async {
    final sent = await c.sendText(_textController.text);
    if (sent && mounted) _textController.clear();
  }

  // Web: .cloud-wrap clamp(230px, 36vh, 330px), mobil min(64vw, 250px).
  // Auf kurzen Bildschirmen kleiner, damit Bühne + Verlauf Platz haben.
  double get _avatarSize {
    final size = MediaQuery.sizeOf(context);
    var value = size.width * 0.64;
    if (value > 290) value = 290;
    if (size.height < 700 && value > 150) value = 150;
    if (size.height >= 700 && size.height < 840 && value > 235) value = 235;
    if (value < 140) value = 140;
    return value;
  }

  String? get _detectedLanguage {
    if (c.turns.isEmpty) return null;
    return switch (c.turns.last.language) {
      'de' => 'Deutsch',
      'fr' => 'Französisch',
      'it' => 'Italienisch',
      final other => other,
    };
  }

  @override
  Widget build(BuildContext context) {
    final reducedMotion = MediaQuery.of(context).disableAnimations;
    return Scaffold(
      backgroundColor: const Color(0xFFECF2F3),
      body: SafeArea(
        child: ListenableBuilder(
          listenable: c,
          builder: (context, _) {
            // Wie Web mobil (style.css max-width 1080px): eine Spalte,
            // die ganze Seite scrollt; Verlaufskarte mit fester Höhe und
            // eigenem Scrollbereich darin.
            final transcriptHeight = MediaQuery.sizeOf(context).height < 700
                ? 320.0
                : 420.0;
            return Column(
              children: [
                _topBar(context),
                Expanded(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.fromLTRB(12, 12, 12, 12),
                    child: Column(
                      children: [
                        _stageCard(context, reducedMotion),
                        const SizedBox(height: 14),
                        SizedBox(
                          height: transcriptHeight,
                          child: _transcriptCard(context),
                        ),
                      ],
                    ),
                  ),
                ),
                _footer(context),
              ],
            );
          },
        ),
      ),
    );
  }

  // Kopfzeile wie .topbar: #F7FAFA, untere Linie, Marke + Badges.
  // Schmal (Web <=640px): Claim und KI-Chip entfallen, Name einzeilig,
  // sonst quetschen die Badges die Marke auf drei Zeilen.
  Widget _topBar(BuildContext context) {
    final theme = Theme.of(context);
    final narrow = MediaQuery.sizeOf(context).width < 640;
    return Container(
      decoration: const BoxDecoration(
        color: Color(0xFFF7FAFA),
        border: Border(bottom: BorderSide(color: _line)),
      ),
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 10),
      child: Row(
        children: [
          Container(
            width: 40,
            height: 40,
            decoration: BoxDecoration(
              color: _tealDeep,
              borderRadius: BorderRadius.circular(11),
            ),
            child: const Icon(Icons.graphic_eq, color: Color(0xFFD9F2EC)),
          ),
          const SizedBox(width: 11),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  AppConfig.productName,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontSize: narrow ? 17 : 19,
                    fontWeight: FontWeight.w700,
                    color: _tealDeep,
                    letterSpacing: -0.3,
                  ),
                ),
                if (!narrow)
                  Text(
                    AppConfig.productClaim,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: theme.textTheme.bodySmall?.copyWith(color: _inkSoft),
                  ),
              ],
            ),
          ),
          if (!narrow) ...[
            Semantics(
              label: AppConfig.aiDisclosure,
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
                decoration: BoxDecoration(
                  color: const Color(0xFFFAF3E3),
                  border: Border.all(color: const Color(0xFFE7D6A8)),
                  borderRadius: BorderRadius.circular(999),
                ),
                child: Text(
                  AppConfig.aiDisclosure,
                  style: theme.textTheme.labelSmall?.copyWith(
                    fontWeight: FontWeight.w600,
                    color: const Color(0xFF6B5410),
                  ),
                ),
              ),
            ),
            const SizedBox(width: 8),
          ],
          Semantics(
            liveRegion: true,
            label: c.connected ? 'Server verbunden' : 'Nicht verbunden',
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
              decoration: BoxDecoration(
                color: c.connected
                    ? const Color(0xFFE9F5F0)
                    : const Color(0xFFEEF3F4),
                border: Border.all(
                  color: c.connected
                      ? const Color(0xFFCFE7DA)
                      : const Color(0xFFD7E1E5),
                ),
                borderRadius: BorderRadius.circular(999),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Container(
                    width: 6,
                    height: 6,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: c.connected
                          ? const Color(0xFF2E8B6E)
                          : const Color(0xFF9AA8B0),
                    ),
                  ),
                  const SizedBox(width: 5),
                  Text(
                    c.connected ? 'Verbunden' : 'Nicht verbunden',
                    style: theme.textTheme.labelSmall,
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  // Bühnen-Karte wie .stage: weiss, Radius 20, Linie + weicher Schatten.
  // Titel (Serif), 3D-Bot, Status, Mikrofonbutton und Einstellungen
  // sitzen alle in dieser Karte – wie im Web.
  Widget _stageCard(BuildContext context, bool reducedMotion) {
    final theme = Theme.of(context);
    final listening = c.phase == VoicePhase.listening;
    final dotColor = switch (c.phase) {
      VoicePhase.listening ||
      VoicePhase.speaking ||
      VoicePhase.thinking => _tealBright,
      VoicePhase.error => _rust,
      VoicePhase.interrupted => const Color(0xFFA98F4F),
      _ => const Color(0xFF98ACB5),
    };
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        color: Colors.white,
        border: Border.all(color: _line),
        borderRadius: BorderRadius.circular(20),
        boxShadow: const [
          BoxShadow(
            color: Color(0x0F132F3E),
            blurRadius: 28,
            offset: Offset(0, 10),
          ),
        ],
      ),
      padding: const EdgeInsets.fromLTRB(18, 20, 18, 16),
      child: Column(
        children: [
          Semantics(
            header: true,
            child: Text(
              'Hoi, ich bin din virtuelle Assistent für '
              'Krankeversicherig.',
              textAlign: TextAlign.center,
              style: const TextStyle(
                fontFamily: 'Georgia',
                fontFamilyFallback: ['Palatino', 'Times New Roman', 'serif'],
                fontSize: 23,
                fontWeight: FontWeight.w600,
                height: 1.3,
                letterSpacing: -0.2,
                color: _ink,
              ),
            ),
          ),
          CloudAssistantAvatar(
            phase: c.phase,
            level: c.level,
            playbackLevel: c.playbackLevel,
            reducedMotion: reducedMotion,
            size: _avatarSize,
          ),
          Semantics(
            liveRegion: true,
            label: phaseLabels[c.phase],
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  width: 8,
                  height: 8,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: dotColor,
                  ),
                ),
                const SizedBox(width: 9),
                Text(
                  phaseLabels[c.phase] ?? '',
                  style: theme.textTheme.titleSmall?.copyWith(
                    fontWeight: FontWeight.w600,
                    letterSpacing: -0.3,
                    color: _ink,
                  ),
                ),
              ],
            ),
          ),
          if (c.capabilities != null)
            Padding(
              padding: const EdgeInsets.only(top: 4),
              child: Text(
                _capabilityLine(),
                textAlign: TextAlign.center,
                style: theme.textTheme.bodySmall?.copyWith(color: _inkFaint),
              ),
            ),
          const SizedBox(height: 14),
          Semantics(
            button: true,
            label: _buttonLabel,
            child: SizedBox(
              width: double.infinity,
              height: 56,
              child: FilledButton.icon(
                onPressed: c.busy ? null : _primaryAction,
                icon: Icon(listening ? Icons.stop : Icons.mic),
                label: Text(
                  _buttonLabel,
                  style: const TextStyle(
                    fontSize: 15,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                style: FilledButton.styleFrom(
                  backgroundColor: listening ? _rust : _tealDeep,
                  foregroundColor: Colors.white,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(999),
                  ),
                ),
              ),
            ),
          ),
          if (c.connected)
            TextButton(onPressed: c.end, child: const Text('Gespräch beenden')),
          const Padding(
            padding: EdgeInsets.only(top: 6),
            child: Divider(height: 1, color: Color(0xFFE7EDEF)),
          ),
          _settings(context),
          if (c.dialect.isNotEmpty)
            const Padding(
              padding: EdgeInsets.only(top: 8),
              child: Text(
                'Rechenantworten auf Basel- und Zürichdeutsch: feste, '
                'geprüfte Sätze · sonst von Apertus umgeschrieben',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 12, color: _inkFaint, height: 1.55),
              ),
            ),
          if (c.error.isNotEmpty || c.notice.isNotEmpty) _message(context),
        ],
      ),
    );
  }

  String _capabilityLine() {
    final caps = c.capabilities!;
    final parts = <String>[
      if (caps.mock) 'UI-Demo (keine fachliche Antwort)',
      if (caps.asr) 'Spracherkennung aktiv',
      if (caps.tts) 'Sprachausgabe verfügbar',
      if (caps.text == true) 'Texteingabe aktiv',
      if (caps.dialectVoices.isNotEmpty)
        'Dialektstimmen: ${caps.dialectVoices.join(', ')}',
    ];
    return parts.isEmpty ? 'Server verbunden' : parts.join(' · ');
  }

  // Einstellungsleiste wie .settings-bar (in der Bühnen-Karte).
  Widget _settings(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.only(top: 12),
      child: Wrap(
        spacing: 14,
        runSpacing: 10,
        alignment: WrapAlignment.center,
        crossAxisAlignment: WrapCrossAlignment.end,
        children: [
          _labelledDropdown<String>(
            label: 'Sprache',
            value: c.language,
            items: [
              for (final option in languageChoices)
                DropdownMenuItem(
                  value: option.value,
                  child: Text(option.label, overflow: TextOverflow.ellipsis),
                ),
            ],
            onChanged: c.phase == VoicePhase.listening
                ? null
                : (value) {
                    if (value != null) c.setLanguage(value);
                  },
          ),
          _labelledDropdown<String>(
            label: 'Dialekt der Antwort',
            value: c.dialect,
            items: [
              for (final option in dialectOptions)
                DropdownMenuItem(
                  value: option.value,
                  child: Text(option.label, overflow: TextOverflow.ellipsis),
                ),
            ],
            onChanged: c.phase == VoicePhase.listening
                ? null
                : (value) {
                    if (value != null) c.setDialect(value);
                  },
          ),
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Switch(
                value: c.speak,
                activeThumbColor: _teal,
                onChanged: c.phase == VoicePhase.listening ? null : c.setSpeak,
              ),
              Text('Antwort vorlesen', style: theme.textTheme.bodyMedium),
            ],
          ),
          if (c.speak && c.dialectVoiceAvailable)
            Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Switch(
                  value: c.dialectVoice,
                  activeThumbColor: _teal,
                  onChanged: c.phase == VoicePhase.listening
                      ? null
                      : c.setDialectVoice,
                ),
                const Flexible(
                  child: Text(
                    'Im Dialekt sprechen (lokale Computerstimme, Prototyp)',
                  ),
                ),
              ],
            ),
          Text(
            'Server: ${widget.backend.displayHost}',
            style: theme.textTheme.labelSmall?.copyWith(color: _inkFaint),
          ),
        ],
      ),
    );
  }

  Widget _labelledDropdown<T>({
    required String label,
    required T value,
    required List<DropdownMenuItem<T>> items,
    required ValueChanged<T?>? onChanged,
  }) {
    return Semantics(
      label: label,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            label.toUpperCase(),
            style: const TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w700,
              letterSpacing: 0.5,
              color: _inkFaint,
            ),
          ),
          const SizedBox(height: 5),
          Container(
            height: 44,
            padding: const EdgeInsets.symmetric(horizontal: 10),
            decoration: BoxDecoration(
              color: const Color(0xFFF7FAFA),
              border: Border.all(color: _line),
              borderRadius: BorderRadius.circular(8),
            ),
            child: DropdownButton<T>(
              value: value,
              items: items,
              onChanged: onChanged,
              underline: const SizedBox.shrink(),
              isDense: true,
              style: Theme.of(context).textTheme.bodyMedium,
            ),
          ),
        ],
      ),
    );
  }

  // Verlaufskarte wie .transcript-card, mit Texteingabe + Fusszeile.
  Widget _transcriptCard(BuildContext context) {
    final theme = Theme.of(context);
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        color: Colors.white,
        border: Border.all(color: _line),
        borderRadius: BorderRadius.circular(20),
        boxShadow: const [
          BoxShadow(
            color: Color(0x0D132F3E),
            blurRadius: 28,
            offset: Offset(0, 10),
          ),
        ],
      ),
      child: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 6),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    'Gesprächsverlauf',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: theme.textTheme.titleSmall?.copyWith(
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Flexible(
                  child: Text(
                    'Nur diese Sitzung · nichts wird gespeichert',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    textAlign: TextAlign.right,
                    style: theme.textTheme.labelSmall?.copyWith(
                      color: _inkFaint,
                    ),
                  ),
                ),
              ],
            ),
          ),
          const Divider(height: 1, color: Color(0xFFE9EFF1)),
          Expanded(
            child: c.turns.isEmpty
                ? SingleChildScrollView(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Raum für Ihre Fragen.',
                          style: TextStyle(
                            fontFamily: 'Georgia',
                            fontFamilyFallback: [
                              'Palatino',
                              'Times New Roman',
                              'serif',
                            ],
                            fontSize: 22,
                            fontWeight: FontWeight.w600,
                            color: _ink,
                          ),
                        ),
                        const SizedBox(height: 6),
                        Text(
                          'Ihre Worte und die Antwort erscheinen hier, '
                          'Quellen direkt bei der Antwort. Stellen Sie '
                          'zum Beispiel eine dieser Fragen:',
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: _inkSoft,
                          ),
                        ),
                        const SizedBox(height: 10),
                        for (final example in examples)
                          Padding(
                            padding: const EdgeInsets.only(bottom: 8),
                            child: Container(
                              width: double.infinity,
                              padding: const EdgeInsets.all(11),
                              decoration: BoxDecoration(
                                color: const Color(0xFFF0F7F6),
                                border: Border.all(
                                  color: const Color(0xFFD8EAE7),
                                ),
                                borderRadius: BorderRadius.circular(12),
                              ),
                              child: Text(
                                '«$example»',
                                style: theme.textTheme.bodySmall?.copyWith(
                                  color: _tealDeep,
                                ),
                              ),
                            ),
                          ),
                      ],
                    ),
                  )
                : Semantics(
                    label: 'Gesprächsverlauf',
                    child: ListView.separated(
                      controller: _scrollController,
                      padding: const EdgeInsets.all(16),
                      itemCount: c.turns.length,
                      separatorBuilder: (_, _) => const Padding(
                        padding: EdgeInsets.symmetric(vertical: 14),
                        child: Divider(height: 1, color: Color(0xFFE6EDEF)),
                      ),
                      itemBuilder: (context, index) => TurnCard(
                        turn: c.turns[index],
                        isLatest: index == c.turns.length - 1,
                      ),
                    ),
                  ),
          ),
          _textInput(context),
          const Divider(height: 1, color: Color(0xFFE9EFF1)),
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 4, 8, 4),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    _detectedLanguage != null
                        ? 'Erkannt: $_detectedLanguage'
                        : 'Transkript nach dem Senden',
                    style: theme.textTheme.labelSmall?.copyWith(
                      color: _inkFaint,
                    ),
                  ),
                ),
                TextButton(
                  onPressed: c.turns.isEmpty ? null : c.clear,
                  child: const Text('Verlauf löschen'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _message(BuildContext context) {
    final isError = c.error.isNotEmpty;
    final text = isError ? c.error : c.notice;
    return Semantics(
      liveRegion: true,
      label: text,
      child: Container(
        width: double.infinity,
        margin: const EdgeInsets.only(top: 12),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        decoration: BoxDecoration(
          color: isError ? const Color(0xFFFBF0EC) : const Color(0xFFEDF4F7),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Text(
          text,
          style: Theme.of(context).textTheme.bodySmall?.copyWith(
            color: isError ? const Color(0xFF83392C) : const Color(0xFF2F5468),
          ),
        ),
      ),
    );
  }

  Widget _textInput(BuildContext context) {
    final hint = c.capabilities != null && !c.textSupported
        ? 'Texteingabe von diesem Server nicht unterstützt'
        : 'Frage schreiben …';
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 8, 12, 8),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: _textController,
              maxLength: AppConfig.maxTextLength,
              textInputAction: TextInputAction.send,
              onSubmitted: (_) => _sendText(),
              decoration: InputDecoration(
                hintText: hint,
                counterText: '',
                filled: true,
                fillColor: const Color(0xFFF7FAFA),
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(999),
                  borderSide: const BorderSide(color: _line),
                ),
                enabledBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(999),
                  borderSide: const BorderSide(color: _line),
                ),
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 12,
                ),
              ),
            ),
          ),
          const SizedBox(width: 8),
          Semantics(
            button: true,
            label: 'Frage senden',
            child: IconButton.filled(
              onPressed: c.busy ? null : _sendText,
              icon: const Icon(Icons.send),
              style: IconButton.styleFrom(
                backgroundColor: _tealDeep,
                foregroundColor: Colors.white,
                minimumSize: const Size(48, 48),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _footer(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 6, 16, 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.shield_outlined, size: 16, color: _teal),
          const SizedBox(width: 6),
          Expanded(
            child: Text(
              '${AppConfig.privacyHint} Keine dauerhafte Speicherung. '
              '${AppConfig.projectLabel}',
              style: Theme.of(
                context,
              ).textTheme.labelSmall?.copyWith(color: _inkFaint),
            ),
          ),
        ],
      ),
    );
  }
}
