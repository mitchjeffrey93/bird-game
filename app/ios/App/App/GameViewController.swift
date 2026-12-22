import UIKit
import WebKit
import Capacitor

/// Shows the game and gives it the app's own plugins. app/web/app.js is the other side of each plugin.
class GameViewController: CAPBridgeViewController {
    override func webViewConfiguration(for instanceConfiguration: InstanceConfiguration) -> WKWebViewConfiguration {
        let configuration = super.webViewConfiguration(for: instanceConfiguration)
        // The game reads its saved progress as it loads, so hand it over before any of the page runs.
        if let data = try? JSONSerialization.data(withJSONObject: SavedPlugin.all), let json = String(data: data, encoding: .utf8) {
            configuration.userContentController.addUserScript(
                WKUserScript(source: "window.__ntbSaved = \(json);", injectionTime: .atDocumentStart, forMainFrameOnly: true))
        }
        return configuration
    }

    override func capacitorDidLoad() {
        // Matches the page behind the game, so it doesn't flash white while loading.
        webView?.isOpaque = false
        webView?.backgroundColor = UIColor(named: "Background")
        bridge?.registerPluginInstance(SavedPlugin())
        bridge?.registerPluginInstance(StorePlugin())
        bridge?.registerPluginInstance(ScoreboardPlugin())
    }
}

/// Keeps a copy of the game's progress and settings in the app's own storage, which iOS never clears by itself
/// and includes in the phone's backups.
@objc(SavedPlugin)
class SavedPlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "SavedPlugin"
    let jsName = "Saved"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "keep", returnType: CAPPluginReturnPromise)
    ]
    private static let storageKey = "savedGame"

    static var all: [String: String] {
        UserDefaults.standard.dictionary(forKey: storageKey) as? [String: String] ?? [:]
    }

    @objc func keep(_ call: CAPPluginCall) {
        guard let key = call.getString("key"), let value = call.getString("value") else {
            return call.reject("A key and a value are needed.")
        }
        DispatchQueue.main.async {
            var saved = Self.all
            saved[key] = value
            UserDefaults.standard.set(saved, forKey: Self.storageKey)
            call.resolve()
        }
    }
}
