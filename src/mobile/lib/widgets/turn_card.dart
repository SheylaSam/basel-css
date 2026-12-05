/// Ein Gesprächszug: Frage, Antwort (optional Dialektfassung), Rechenweg,
/// Quellen und Kontakte — nur mit Daten des Backends, nichts erfunden.
library;

import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../config/app_config.dart';
import '../models/voice_models.dart';
import '../state/conversation_controller.dart';

const behaviorLabels = <String, String>{
  'antwort': 'Antwort',
  'rueckfrage': 'Rückfrage',
  'keine_empfehlung': 'Neutrale Einordnung',
  'uebergabe': 'Kundenservice',
  'medizin': 'Medizinische Beratung',
};

String chf(double value) {
  final fixed = value % 1 == 0
      ? value.toStringAsFixed(0)
      : value.toStringAsFixed(2);
  final parts = fixed.split('.');
  final whole = parts[0].replaceAllMapped(
    RegExp(r'(\d)(?=(\d{3})+(?!\d))'),
    (m) => "${m[1]}'",
  );
  return parts.length > 1 ? '$whole.${parts[1]}' : whole;
}

class TurnCard extends StatefulWidget {
  const TurnCard({super.key, required this.turn, required this.isLatest});

  final ConversationTurn turn;
  final bool isLatest;

  @override
  State<TurnCard> createState() => _TurnCardState();
}

class _TurnCardState extends State<TurnCard> {
  bool _showStandard = false;

  Future<void> _open(String? link) async {
    if (link == null) return;
    final uri = Uri.tryParse(link);
    if (uri == null) return;
    await launchUrl(uri, mode: LaunchMode.externalApplication);
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final turn = widget.turn;
    String? dialectLabel;
    for (final option in dialectOptions) {
      if (option.value == turn.dialect) dialectLabel = option.label;
    }
    return Semantics(
      container: true,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                radius: 13,
                backgroundColor: const Color(0xFFE8EFF2),
                child: Text(
                  'Sie',
                  style: theme.textTheme.labelSmall?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFF3F6174),
                    fontSize: 9,
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  turn.partial ? 'Ihre Frage · wird erkannt' : 'Ihre Frage',
                  style: theme.textTheme.labelMedium?.copyWith(
                    fontWeight: FontWeight.w600,
                    color: const Color(0xFF47616F),
                  ),
                ),
              ),
              if (turn.language != null)
                Text(
                  turn.language!,
                  style: theme.textTheme.labelSmall?.copyWith(
                    color: const Color(0xFF637B88),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 6),
          Text(
            turn.transcript.isNotEmpty
                ? turn.transcript
                : turn.failed
                ? 'Keine Frage übernommen.'
                : 'Transkript wird verarbeitet …',
            style: theme.textTheme.bodyMedium?.copyWith(
              color: const Color(0xFF3D5A6A),
            ),
          ),
          if (turn.answer.isNotEmpty) ...[
            const SizedBox(height: 16),
            Row(
              children: [
                const CircleAvatar(
                  radius: 13,
                  backgroundColor: Color(0xFFE2F2EE),
                  child: Icon(
                    Icons.graphic_eq,
                    size: 13,
                    color: Color(0xFF0B6E6A),
                  ),
                ),
                const SizedBox(width: 8),
                Text(
                  AppConfig.productName,
                  style: theme.textTheme.labelMedium?.copyWith(
                    fontWeight: FontWeight.w600,
                    color: const Color(0xFF47616F),
                  ),
                ),
                if (turn.behavior != null) ...[
                  const SizedBox(width: 8),
                  Text(
                    behaviorLabels[turn.behavior] ?? '',
                    style: theme.textTheme.labelSmall?.copyWith(
                      color: const Color(0xFF637B88),
                    ),
                  ),
                ],
              ],
            ),
            const SizedBox(height: 6),
            if (turn.answerDialect != null) ...[
              Row(
                children: [
                  Expanded(
                    child: Text(
                      _showStandard
                          ? 'Hochdeutsch'
                          : (dialectLabel ?? turn.dialect ?? ''),
                      style: theme.textTheme.labelMedium?.copyWith(
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                  TextButton(
                    onPressed: () =>
                        setState(() => _showStandard = !_showStandard),
                    child: Text(
                      _showStandard
                          ? 'Dialekt anzeigen'
                          : 'Hochdeutsch anzeigen',
                    ),
                  ),
                ],
              ),
              Text(
                _showStandard ? turn.answer : turn.answerDialect!,
                style: theme.textTheme.bodyMedium,
              ),
              if (!_showStandard && turn.dialectSource != null)
                Padding(
                  padding: const EdgeInsets.only(top: 4),
                  child: Text(
                    turn.dialectSource == 'reviewed'
                        ? 'Feste Sätze, von Muttersprachlern geprüft'
                        : 'Von Apertus umgeschrieben, nicht von '
                              'Muttersprachlern geprüft',
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: const Color(0xFF637B88),
                    ),
                  ),
                ),
            ] else ...[
              Text(turn.answer, style: theme.textTheme.bodyMedium),
              if (turn.dialectRequested.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.only(top: 4),
                  child: Text(
                    'Keine Dialektfassung für diese Antwort.',
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: const Color(0xFF637B88),
                    ),
                  ),
                ),
            ],
            if (turn.calculation != null)
              _CalculationCard(calc: turn.calculation!),
            if (turn.sources.isNotEmpty) ...[
              const SizedBox(height: 12),
              Text(
                'QUELLEN ZUR ANTWORT',
                style: theme.textTheme.labelSmall?.copyWith(
                  fontWeight: FontWeight.w700,
                  letterSpacing: 0.5,
                  color: const Color(0xFF47616F),
                ),
              ),
              for (var i = 0; i < turn.sources.length; i++)
                _LinkRow(
                  index: i + 1,
                  label: turn.sources[i].label,
                  link: turn.sources[i].link,
                  onOpen: _open,
                ),
            ],
            if (turn.contacts.isNotEmpty) ...[
              const SizedBox(height: 12),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: const Color(0xFFEAF5F2),
                  border: Border.all(color: const Color(0xFFD3E9E1)),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'NÄCHSTER SCHRITT',
                      style: theme.textTheme.labelSmall?.copyWith(
                        fontWeight: FontWeight.w700,
                        letterSpacing: 0.5,
                        color: const Color(0xFF47616F),
                      ),
                    ),
                    for (final contact in turn.contacts) ...[
                      const SizedBox(height: 6),
                      if (contact.link != null)
                        InkWell(
                          onTap: () => _open(contact.link),
                          child: Text(
                            '${contact.label} ↗',
                            style: theme.textTheme.bodyMedium?.copyWith(
                              color: const Color(0xFF17536E),
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        )
                      else
                        Text(
                          contact.label,
                          style: theme.textTheme.bodyMedium?.copyWith(
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      if (contact.detail != null && contact.detail!.isNotEmpty)
                        Text(contact.detail!, style: theme.textTheme.bodySmall),
                    ],
                  ],
                ),
              ),
            ],
          ],
        ],
      ),
    );
  }
}

class _LinkRow extends StatelessWidget {
  const _LinkRow({
    required this.index,
    required this.label,
    required this.link,
    required this.onOpen,
  });

  final int index;
  final String label;
  final String? link;
  final void Function(String?) onOpen;

  @override
  Widget build(BuildContext context) {
    final content = Row(
      children: [
        Text(
          '$index',
          style: Theme.of(context).textTheme.labelSmall?.copyWith(
            color: const Color(0xFF637B88),
            fontWeight: FontWeight.w700,
          ),
        ),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            label,
            style: Theme.of(
              context,
            ).textTheme.bodySmall?.copyWith(color: const Color(0xFF17536E)),
          ),
        ),
        if (link != null)
          const Icon(Icons.north_east, size: 15, color: Color(0xFF17536E)),
      ],
    );
    return Padding(
      padding: const EdgeInsets.only(top: 6),
      child: link == null
          ? content
          : InkWell(
              onTap: () => onOpen(link),
              borderRadius: BorderRadius.circular(8),
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 8,
                ),
                decoration: BoxDecoration(
                  border: Border.all(color: const Color(0xFFDCE9EC)),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: content,
              ),
            ),
    );
  }
}

class _CalculationCard extends StatelessWidget {
  const _CalculationCard({required this.calc});

  final Calculation calc;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    String share(double v) =>
        calc.bill > 0 ? '${(v / calc.bill * 100).toStringAsFixed(0)}%' : '0%';
    return Semantics(
      label:
          'Rechenweg: Rechnung CHF ${chf(calc.bill)}: Franchise '
          'CHF ${chf(calc.fromDeductible)}, Selbstbehalt '
          'CHF ${chf(calc.coPay)}, Versicherung CHF ${chf(calc.insurerPays)}',
      child: Container(
        width: double.infinity,
        margin: const EdgeInsets.only(top: 12),
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          border: Border.all(color: const Color(0xFFDCE9EC)),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Rechenweg',
              style: theme.textTheme.titleSmall?.copyWith(
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 8),
            ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: Row(
                children: [
                  if (calc.fromDeductible > 0)
                    Expanded(
                      flex: (calc.fromDeductible * 1000).round(),
                      child: Container(
                        height: 8,
                        color: const Color(0xFF0B6E6A),
                      ),
                    ),
                  if (calc.coPay > 0)
                    Expanded(
                      flex: (calc.coPay * 1000).round(),
                      child: Container(
                        height: 8,
                        color: const Color(0xFF7FB3AC),
                      ),
                    ),
                  if (calc.insurerPays > 0)
                    Expanded(
                      flex: (calc.insurerPays * 1000).round(),
                      child: Container(
                        height: 8,
                        color: const Color(0xFFBFDCD6),
                      ),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 8),
            _row(context, 'Rechnung', 'CHF ${chf(calc.bill)}'),
            _row(
              context,
              'Franchise (${share(calc.fromDeductible)})',
              'CHF ${chf(calc.fromDeductible)}',
            ),
            _row(
              context,
              'Selbstbehalt 10 %${calc.capReached ? ' (Obergrenze erreicht)' : ''}',
              'CHF ${chf(calc.coPay)}',
            ),
            _row(context, 'Sie zahlen', 'CHF ${chf(calc.youPay)}', bold: true),
            _row(context, 'Versicherung zahlt', 'CHF ${chf(calc.insurerPays)}'),
            const SizedBox(height: 6),
            Text(
              'Danach im Kalenderjahr noch offen: Franchise '
              'CHF ${chf(calc.deductibleLeft)} von ${chf(calc.deductible)} · '
              'Selbstbehalt bis zur Obergrenze CHF ${chf(calc.coPayLeft)} '
              'von ${chf(calc.coPayCap)}',
              style: theme.textTheme.bodySmall?.copyWith(
                color: const Color(0xFF47616F),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _row(
    BuildContext context,
    String label,
    String value, {
    bool bold = false,
  }) {
    final style = Theme.of(context).textTheme.bodySmall?.copyWith(
      fontWeight: bold ? FontWeight.w700 : FontWeight.w400,
    );
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        children: [
          Expanded(child: Text(label, style: style)),
          Text(value, style: style),
        ],
      ),
    );
  }
}
