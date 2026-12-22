import GameKit
import Capacitor

/// The daily and weekly scoreboards. Game Center holds the players, friends and scores, so the app keeps none of it.
@objc(ScoreboardPlugin)
class ScoreboardPlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "ScoreboardPlugin"
    let jsName = "Scoreboard"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "submit", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "show", returnType: CAPPluginReturnPromise)
    ]

    private var signIn: UIViewController?
    private var openAfterSignIn = false

    override func load() {
        DispatchQueue.main.async {
            // Players already signed in on their phone are recognised straight away. Anyone else is only asked
            // to sign in when they tap Scoreboard, never as the app opens.
            GKLocalPlayer.local.authenticateHandler = { [weak self] viewController, _ in
                guard let self else { return }
                self.signIn = viewController
                guard GKLocalPlayer.local.isAuthenticated else { return }
                self.bridge?.triggerWindowJSEvent(eventName: "ntbSignedIn")
                if self.openAfterSignIn {
                    self.openAfterSignIn = false
                    self.openBoards()
                }
            }
        }
    }

    /// Sends a score only if Game Center's current board is the one the score belongs to. Phones with the wrong
    /// date, or a board that has just restarted, would otherwise put it on another day's board.
    @objc func submit(_ call: CAPPluginCall) {
        guard let board = call.getString("board"), let score = call.getInt("score"), let opens = call.getDouble("opens") else {
            return call.reject("A board, a score and an opening time are needed.")
        }
        guard GKLocalPlayer.local.isAuthenticated else { return call.resolve(["ok": false]) }
        Task {
            do {
                guard let current = try await GKLeaderboard.loadLeaderboards(IDs: [board]).first,
                      let start = current.startDate, abs(start.timeIntervalSince1970 - opens / 1000) < 60 else {
                    return call.resolve(["ok": false])
                }
                try await current.submitScore(score, context: 0, player: GKLocalPlayer.local)
                call.resolve(["ok": true])
            } catch {
                call.resolve(["ok": false])
            }
        }
    }

    @objc func show(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            if GKLocalPlayer.local.isAuthenticated {
                self.openBoards()
            } else if let signIn = self.signIn {
                self.openAfterSignIn = true
                self.bridge?.viewController?.present(signIn, animated: true)
            } else {
                return call.reject("Sign in to Game Center in your iPhone's Settings to join the scoreboard.")
            }
            call.resolve()
        }
    }

    private func openBoards() {
        GKAccessPoint.shared.trigger(state: .leaderboards) {}
    }
}
