/// Backend-Basis-URL, konfigurierbar über
/// `--dart-define=BACKEND_URL=http://10.0.2.2:8765`.
///
/// Daraus werden HTTP- (Health) und WebSocket-URL abgeleitet. Standard ist
/// der Hostrechner über Loopback (iOS-Simulator). Für den Android-Emulator
/// `http://10.0.2.2:8765`, für ein physisches Gerät die LAN-IP des Rechners
/// verwenden. Entfernte Server immer über HTTPS/WSS ansprechen.
library;

class BackendConfig {
  const BackendConfig._(this.baseUri);

  /// Rohwert aus --dart-define (leer = Standard).
  static const _definedUrl = String.fromEnvironment(
    'BACKEND_URL',
    defaultValue: '',
  );

  static const _defaultUrl = 'http://127.0.0.1:8765';

  final Uri baseUri;

  /// Aktive Konfiguration; [raw] ist für Tests injizierbar.
  factory BackendConfig([String? raw]) {
    final value = (raw ?? (_definedUrl.isEmpty ? _defaultUrl : _definedUrl))
        .trim();
    var uri = Uri.parse(value);
    // ws/wss-Eingaben auf das HTTP-Schema normalisieren.
    if (uri.scheme == 'ws') {
      uri = uri.replace(scheme: 'http');
    } else if (uri.scheme == 'wss') {
      uri = uri.replace(scheme: 'https');
    }
    if (uri.scheme != 'http' && uri.scheme != 'https') {
      throw FormatException('BACKEND_URL muss http(s):// oder ws(s):// sein.');
    }
    if (uri.host.isEmpty) {
      throw FormatException('BACKEND_URL ohne Host: $value');
    }
    // Pfad auf die Wurzel begrenzen; der Server hängt /voice/... selbst an.
    uri = uri.replace(path: '', query: null, fragment: null);
    return BackendConfig._(uri);
  }

  bool get isSecure => baseUri.scheme == 'https';

  /// GET /voice/health
  Uri get healthUri => baseUri.replace(path: '/voice/health');

  /// WebSocket /voice/ws (ws aus http, wss aus https).
  Uri get webSocketUri =>
      baseUri.replace(scheme: isSecure ? 'wss' : 'ws', path: '/voice/ws');

  /// Anzeige für die Einstellungsansicht, ohne Zugangsdaten.
  String get displayHost =>
      '${baseUri.scheme}://${baseUri.host}${baseUri.hasPort ? ':${baseUri.port}' : ''}';

  @override
  String toString() => displayHost;
}
