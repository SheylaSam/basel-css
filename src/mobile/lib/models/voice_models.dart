/// Dart-Nachbildung des Eventvertrags aus src/web/app/contracts.ts.
///
/// Unbekannte oder optionale Felder dürfen den Client nie zum Absturz
/// bringen: Jede Auswertung ist defensiv (Typprüfung statt Casts).
library;

import 'dart:convert';

typedef JsonMap = Map<String, dynamic>;

JsonMap? asMap(Object? value) =>
    value is Map ? value.map((k, v) => MapEntry(k.toString(), v)) : null;

String? asString(Object? value) => value is String ? value : null;

bool? asBool(Object? value) => value is bool ? value : null;

double? asDouble(Object? value) =>
    value is num && !value.isNaN && !value.isInfinite ? value.toDouble() : null;

/// Nur nützliche, nicht ausführbare Links des Backends (contracts.ts).
String? safeLink(String? value) {
  if (value == null || value.isEmpty) return null;
  final uri = Uri.tryParse(value);
  if (uri == null) return null;
  if (uri.scheme == 'https' || uri.scheme == 'http' || uri.scheme == 'tel') {
    return uri.toString();
  }
  return null;
}

class Source {
  const Source({required this.label, this.url});

  final String label;
  final String? url;

  String? get link => safeLink(url);

  static Source? fromJson(Object? raw) {
    final map = asMap(raw);
    final label = map == null ? null : asString(map['label']);
    if (label == null) return null;
    return Source(label: label, url: asString(map?['url']));
  }
}

class Contact {
  const Contact({required this.label, this.url, this.detail});

  final String label;
  final String? url;
  final String? detail;

  String? get link => safeLink(url);

  static Contact? fromJson(Object? raw) {
    final map = asMap(raw);
    final label = map == null ? null : asString(map['label']);
    if (label == null) return null;
    return Contact(
      label: label,
      url: asString(map?['url']),
      detail: asString(map?['detail']),
    );
  }
}

/// Rechenweg aus dem Core (CHF), nur bei Rechenantworten.
class Calculation {
  const Calculation({
    required this.bill,
    required this.deductible,
    required this.deductibleBefore,
    required this.fromDeductible,
    required this.coPay,
    required this.youPay,
    required this.insurerPays,
    required this.deductibleLeft,
    required this.coPayLeft,
    required this.coPayCap,
    required this.capReached,
  });

  final double bill;
  final double deductible;
  final double deductibleBefore;
  final double fromDeductible;
  final double coPay;
  final double youPay;
  final double insurerPays;
  final double deductibleLeft;
  final double coPayLeft;
  final double coPayCap;
  final bool capReached;

  /// Nur vollständige, plausible Zahlen übernehmen (wie Serverseite).
  static Calculation? fromJson(Object? raw) {
    final map = asMap(raw);
    if (map == null) return null;
    double? req(String key) => asDouble(map[key]);
    final bill = req('bill');
    final deductible = req('deductible');
    final deductibleBefore = req('deductibleBefore');
    final fromDeductible = req('fromDeductible');
    final coPay = req('coPay');
    final youPay = req('youPay');
    final insurerPays = req('insurerPays');
    final deductibleLeft = req('deductibleLeft');
    final coPayLeft = req('coPayLeft');
    final coPayCap = req('coPayCap');
    final capReached = map['capReached'];
    if ([
      bill,
      deductible,
      deductibleBefore,
      fromDeductible,
      coPay,
      youPay,
      insurerPays,
      deductibleLeft,
      coPayLeft,
      coPayCap,
    ].contains(null)) {
      return null;
    }
    if (capReached is! bool) return null;
    if ((youPay! + insurerPays! - bill!).abs() > 0.01) return null;
    return Calculation(
      bill: bill,
      deductible: deductible!,
      deductibleBefore: deductibleBefore!,
      fromDeductible: fromDeductible!,
      coPay: coPay!,
      youPay: youPay,
      insurerPays: insurerPays,
      deductibleLeft: deductibleLeft!,
      coPayLeft: coPayLeft!,
      coPayCap: coPayCap!,
      capReached: capReached,
    );
  }
}

class Capabilities {
  const Capabilities({
    required this.mock,
    required this.asr,
    required this.tts,
    required this.streaming,
    this.text,
    this.dialectVoices = const [],
  });

  final bool mock;
  final bool asr;
  final bool tts;
  final bool streaming;

  /// Server nimmt getippte Fragen an; fehlt bei älteren Servern.
  final bool? text;

  /// Dialekte mit lokaler Dialektstimme; fehlt bei älteren Servern.
  final List<String> dialectVoices;

  bool get supportsText => text == true;

  static Capabilities? fromJson(Object? raw) {
    final map = asMap(raw);
    if (map == null) return null;
    final mock = asBool(map['mock']);
    final asr = asBool(map['asr']);
    final tts = asBool(map['tts']);
    final streaming = asBool(map['streaming']);
    if (mock == null || asr == null || tts == null || streaming == null) {
      return null;
    }
    final voicesRaw = map['dialectVoices'];
    final voices = <String>[
      if (voicesRaw is List)
        for (final v in voicesRaw)
          if (v is String) v,
    ];
    return Capabilities(
      mock: mock,
      asr: asr,
      tts: tts,
      streaming: streaming,
      text: asBool(map['text']),
      dialectVoices: voices,
    );
  }
}

const behaviorValues = {
  'antwort',
  'rueckfrage',
  'keine_empfehlung',
  'uebergabe',
  'medizin',
};

/// Ein validiertes Server-Ereignis (ohne Hülle).
sealed class VoiceEvent {
  const VoiceEvent();
}

class ConversationReady extends VoiceEvent {
  const ConversationReady(this.capabilities);
  final Capabilities capabilities;
}

class TranscriptEvent extends VoiceEvent {
  const TranscriptEvent({
    required this.text,
    required this.isFinal,
    this.language,
  });
  final String text;
  final bool isFinal;
  final String? language;
}

class AssistantStatus extends VoiceEvent {
  const AssistantStatus(this.status);
  final String status; // thinking | speaking
}

class AssistantText extends VoiceEvent {
  const AssistantText({
    required this.text,
    this.sources = const [],
    this.contacts = const [],
    this.behavior,
    this.dialectText,
    this.dialect,
    this.dialectSource,
    this.calculation,
  });
  final String text;
  final List<Source> sources;
  final List<Contact> contacts;
  final String? behavior;
  final String? dialectText;
  final String? dialect;
  final String? dialectSource; // reviewed | apertus
  final Calculation? calculation;
}

class AssistantAudio extends VoiceEvent {
  const AssistantAudio({required this.bytes, required this.format});
  final List<int> bytes;
  final String format; // Audio-MIME-Typ, z. B. audio/wav
}

class AssistantInterrupted extends VoiceEvent {
  const AssistantInterrupted();
}

class TurnComplete extends VoiceEvent {
  const TurnComplete();
}

class ConversationError extends VoiceEvent {
  const ConversationError({required this.message, this.recoverable});
  final String message;
  final bool? recoverable;
}

/// Validierung wie validateEvent in adapters.ts; wirft nie, liefert null
/// bei ungültigen Ereignissen.
VoiceEvent? parseVoiceEvent(Object? raw) {
  final map = asMap(raw);
  if (map == null) return null;
  switch (asString(map['type'])) {
    case 'conversation.ready':
      final caps = Capabilities.fromJson(map['capabilities']);
      return caps == null ? null : ConversationReady(caps);
    case 'transcript.partial':
    case 'transcript.final':
      final text = asString(map['text']);
      if (text == null) return null;
      return TranscriptEvent(
        text: text,
        isFinal: map['type'] == 'transcript.final',
        language: asString(map['language']),
      );
    case 'assistant.status':
      final status = asString(map['status']);
      if (status != 'thinking' && status != 'speaking') return null;
      return AssistantStatus(status!);
    case 'assistant.text':
      final text = asString(map['text']);
      if (text == null) return null;
      final behavior = asString(map['behavior']);
      if (behavior != null && !behaviorValues.contains(behavior)) return null;
      List<T> list<T>(String key, T? Function(Object?) from) {
        final rawList = map[key];
        if (rawList is! List) return <T>[];
        return [for (final item in rawList.take(50)) ?from(item)];
      }

      final dialectSource = asString(map['dialectSource']);
      if (dialectSource != null &&
          dialectSource != 'reviewed' &&
          dialectSource != 'apertus') {
        return null;
      }
      return AssistantText(
        text: text,
        sources: list('sources', Source.fromJson),
        contacts: list('contacts', Contact.fromJson),
        behavior: behavior,
        dialectText: asString(map['dialectText']),
        dialect: asString(map['dialect']),
        dialectSource: dialectSource,
        calculation: Calculation.fromJson(map['calculation']),
      );
    case 'assistant.audio':
      final base64Value = asString(map['base64']);
      final format = asString(map['format']);
      if (base64Value == null || base64Value.length > 24000000) return null;
      if (format == null || !format.startsWith('audio/')) return null;
      try {
        return AssistantAudio(bytes: base64Decode(base64Value), format: format);
      } on FormatException {
        return null;
      }
    case 'assistant.interrupted':
      return const AssistantInterrupted();
    case 'turn.complete':
      return const TurnComplete();
    case 'conversation.error':
      final message = asString(map['message']);
      if (message == null) return null;
      return ConversationError(
        message: message,
        recoverable: asBool(map['recoverable']),
      );
    default:
      return null;
  }
}

/// Server-Hülle {id, turn, event}.
class Envelope {
  const Envelope({required this.id, required this.turn, required this.event});

  final int id;
  final int turn;
  final VoiceEvent event;

  static Envelope? fromJsonString(String raw) {
    Object? decoded;
    try {
      decoded = jsonDecode(raw);
    } on FormatException {
      return null;
    }
    final map = asMap(decoded);
    if (map == null) return null;
    final id = map['id'];
    final turn = map['turn'];
    if (id is! int || turn is! int) return null;
    final event = parseVoiceEvent(map['event']);
    if (event == null) return null;
    return Envelope(id: id, turn: turn, event: event);
  }
}
