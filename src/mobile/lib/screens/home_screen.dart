/// Hauptansicht: Bühne mit Sprachwolke, Gesprächsverlauf, Einstellungen,
/// Texteingabe und grossem Mikrofonbutton (Sprechknopf-Modus).
library;

import 'package:flutter/material.dart';

import '../config/app_config.dart';
import '../config/backend_config.dart';
import '../state/conversation_controller.dart';
import '../widgets/turn_card.dart';
import '../widgets/voice_cloud.dart';

const examples = <String>[
  'Was ist der Unterschied zwischen Franchise und Selbstbehalt?',
  'Meine Rechnung ist da. Was zahle ich selbst, was übernimmt die '
      'Versicherung?',
  'Welche Franchise soll ich wählen?',
];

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

  @override
  Widget build(BuildContext context) {
    final reducedMotion = MediaQuery.of(context).disableAnimations;
    return Scaffold(
      body: SafeArea(
        child: ListenableBuilder(
          listenable: c,
          builder: (context, _) {
            return Column(
              children: [
                _header(context),
                _stage(context, reducedMotion),
                _settings(context),
                Expanded(child: _transcript(context)),
                if (c.error.isNotEmpty || c.notice.isNotEmpty)
                  _message(context),
                _textInput(context),
                _micBar(context),
                _footer(context),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _header(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 10, 16, 6),
      child: Row(
        children: [
          Container(
            width: 40,
            height: 40,
            decoration: BoxDecoration(
              color: const Color(0xFF0D4F63),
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
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFF0D4F63),
                    letterSpacing: -0.3,
                  ),
                ),
                Text(
                  AppConfig.productClaim,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF47616F),
                  ),
                ),
              ],
            ),
          ),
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

  Widget _stage(BuildContext context, bool reducedMotion) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Column(
        children: [
          Semantics(
            header: true,
            child: Text(
              'Hoi, ich bin din virtuelle Assistent für '
              'Krankeversicherig.',
              textAlign: TextAlign.center,
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.w600,
                height: 1.3,
              ),
            ),
          ),
          VoiceCloud(
            phase: c.phase,
            level: c.level,
            playbackLevel: c.playbackLevel,
            reducedMotion: reducedMotion,
            size: MediaQuery.sizeOf(context).height < 720 ? 128 : 230,
          ),
          Semantics(
            liveRegion: true,
            label: phaseLabels[c.phase],
            child: Text(
              phaseLabels[c.phase] ?? '',
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w600,
                letterSpacing: -0.3,
              ),
            ),
          ),
          if (c.capabilities != null)
            Text(
              _capabilityLine(),
              textAlign: TextAlign.center,
              style: theme.textTheme.bodySmall?.copyWith(
                color: const Color(0xFF637B88),
              ),
            ),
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

  Widget _settings(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 4),
      child: Wrap(
        spacing: 10,
        runSpacing: 8,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          _dropdown<String>(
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
          _dropdown<String>(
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
                  onChanged: c.phase == VoicePhase.listening
                      ? null
                      : c.setDialectVoice,
                ),
                Flexible(
                  child: Text(
                    'Im Dialekt sprechen (lokale Computerstimme, Prototyp)',
                    style: theme.textTheme.bodyMedium,
                  ),
                ),
              ],
            ),
          Text(
            'Server: ${widget.backend.displayHost}',
            style: theme.textTheme.labelSmall?.copyWith(
              color: const Color(0xFF637B88),
            ),
          ),
        ],
      ),
    );
  }

  Widget _dropdown<T>({
    required String label,
    required T value,
    required List<DropdownMenuItem<T>> items,
    required ValueChanged<T?>? onChanged,
  }) {
    return Semantics(
      label: label,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10),
        decoration: BoxDecoration(
          color: const Color(0xFFF7FAFA),
          border: Border.all(color: const Color(0xFFD7E1E5)),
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
    );
  }

  Widget _transcript(BuildContext context) {
    final theme = Theme.of(context);
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 8, 16, 8),
      decoration: BoxDecoration(
        color: Colors.white,
        border: Border.all(color: const Color(0xFFD7E1E5)),
        borderRadius: BorderRadius.circular(20),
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
                    style: theme.textTheme.titleSmall?.copyWith(
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
                Text(
                  'Nur diese Sitzung · nichts wird gespeichert',
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: const Color(0xFF637B88),
                  ),
                ),
                if (c.turns.isNotEmpty)
                  TextButton(
                    onPressed: c.clear,
                    child: const Text('Verlauf löschen'),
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
                        Text(
                          'Raum für Ihre Fragen.',
                          style: theme.textTheme.titleSmall?.copyWith(
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                        const SizedBox(height: 6),
                        Text(
                          'Ihre Worte und die Antwort erscheinen hier, '
                          'Quellen direkt bei der Antwort. Stellen Sie '
                          'zum Beispiel eine dieser Fragen:',
                          style: theme.textTheme.bodyMedium?.copyWith(
                            color: const Color(0xFF47616F),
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
                                  color: const Color(0xFF0D4F63),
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
        margin: const EdgeInsets.fromLTRB(16, 0, 16, 8),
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
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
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
                  borderSide: const BorderSide(color: Color(0xFFD7E1E5)),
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
                backgroundColor: const Color(0xFF0D4F63),
                foregroundColor: Colors.white,
                minimumSize: const Size(48, 48),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _micBar(BuildContext context) {
    final listening = c.phase == VoicePhase.listening;
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
      child: Column(
        children: [
          if (c.phase == VoicePhase.speaking || c.phase == VoicePhase.thinking)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: OutlinedButton.icon(
                onPressed: c.interrupt,
                icon: const Icon(Icons.stop_circle_outlined),
                label: const Text('Antwort unterbrechen'),
              ),
            ),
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
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                style: FilledButton.styleFrom(
                  backgroundColor: listening
                      ? const Color(0xFFA83C2A)
                      : const Color(0xFF0D4F63),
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
        ],
      ),
    );
  }

  Widget _footer(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 4),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.shield_outlined, size: 16, color: Color(0xFF0B6E6A)),
          const SizedBox(width: 6),
          Expanded(
            child: Text(
              '${AppConfig.privacyHint} Keine dauerhafte Speicherung. '
              '${AppConfig.projectLabel}',
              style: Theme.of(
                context,
              ).textTheme.labelSmall?.copyWith(color: const Color(0xFF637B88)),
            ),
          ),
        ],
      ),
    );
  }
}
