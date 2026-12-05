/// Zentrale Produkt-, Sprach- und Verbindungskonfiguration.
///
/// Produkttexte und Sprachcodes spiegeln src/web/app/config.ts und
/// src/web/app/contracts.ts. Keine API-Schlüssel im Client: Die App spricht
/// ausschliesslich mit dem eigenen Python-Sprachserver.
library;

/// Produkttexte (identisch zu src/web/app/config.ts).
abstract final class AppConfig {
  static const productName = 'CSS Voice';
  static const productClaim = 'Einfach darüber sprechen.';
  static const aiDisclosure = 'KI-Assistent · Demo';
  static const projectLabel = '404 Sleep Not Found × Hack Apertus Basel';
  static const privacyHint =
      'Sie sprechen mit einer KI. Bitte keine Versichertennummern, '
      'persönlichen Rechnungsdaten oder Gesundheitsangaben nennen. '
      'Keine medizinische Beratung.';

  /// Vorlesen ist ein optionales Zusatzziel; die Textantwort zählt.
  /// Standard wie in der Webapp: aus (App.tsx: `speak = false`).
  static const speakByDefault = false;

  /// Getippte Frage: Serverlimit (src/voice/server.py MAX_TEXT).
  static const maxTextLength = 1000;

  /// Gesprächsverlauf nur im Arbeitsspeicher, wie in der Webapp begrenzt.
  static const maxTurnsInMemory = 20;
}

/// Eine unterstützte Interaktionssprache.
class LanguageOption {
  const LanguageOption(this.value, this.label, this.note);

  /// Backend-Code: de | de-CH | it | fr | auto.
  final String value;
  final String label;
  final String note;
}

/// Verbindliche Reihenfolge (contracts.ts): Hochdeutsch, Schweizerdeutsch,
/// Italienisch, Französisch. Dieselben Codes gelten für Web und Flutter.
const languageOptions = <LanguageOption>[
  LanguageOption('de', 'Hochdeutsch', 'Erste vollständige Sprachversion'),
  LanguageOption(
    'de-CH',
    'Schweizerdeutsch',
    'Dialekt wird nicht automatisch erkannt. Die Antwort erfolgt auf '
        'Hochdeutsch; die Dialektqualität ist ungeprüft.',
  ),
  LanguageOption(
    'it',
    'Italiano',
    'Vorbereitet: Erkennung anschliessbar, passende Antwortstimme noch '
        'nicht angebunden.',
  ),
  LanguageOption(
    'fr',
    'Français',
    'Vorbereitet: Erkennung verfügbar, passende Antwortstimme noch nicht '
        'angebunden.',
  ),
];

/// Erkennungsmodus, getrennt von den vier Interaktionssprachen.
const autoLanguage = LanguageOption(
  'auto',
  'Automatisch (Backend-Erkennung)',
  'Die Antwortsprache folgt nur dann der Erkennung, wenn das Backend eine '
      'Sprache meldet. Schweizerdeutsch wird nicht automatisch erkannt.',
);

/// Alle wählbaren Modi: zuerst Auto, dann die Sprachen in fixer Reihenfolge.
const languageChoices = <LanguageOption>[autoLanguage, ...languageOptions];

/// Dialekte der Antwort; Codes wie src/core/dialekt.py, '' = Hochdeutsch.
const dialectOptions = <({String value, String label})>[
  (value: '', label: 'Hochdeutsch'),
  (value: 'vs', label: 'Walliserdeutsch'),
  (value: 'bs', label: 'Baseldeutsch'),
  (value: 'be', label: 'Berndeutsch'),
  (value: 'zh', label: 'Zürichdeutsch'),
  (value: 'ag', label: 'Aargauerdeutsch'),
  (value: 'lu', label: 'Luzerner-/Innerschweizerdeutsch'),
  (value: 'sg', label: 'St. Gallerdeutsch'),
  (value: 'gr', label: 'Bündnerdeutsch'),
];

/// Standard-MIME-Typ der Aufnahme. `record` erzeugt AAC im MP4-Container
/// (.m4a); PyAV/faster-whisper dekodiert ihn im Server (src/voice/asr.py).
abstract final class AudioConfig {
  static const recordMimeType = 'audio/mp4';
  static const recordFileExtension = 'm4a';
  static const sampleRate = 16000;
  static const maxRecordingSeconds = 60;
  static const silenceNoticeSeconds = 8;
}
