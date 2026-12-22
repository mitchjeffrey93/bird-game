import XCTest
import StoreKitTest

/// Plays the real app in the simulator, with a pretend App Store so the purchase can be tried for free.
final class GameTests: XCTestCase {
    private let app = XCUIApplication()
    private var store: SKTestSession!

    override func setUpWithError() throws {
        continueAfterFailure = false
        store = try SKTestSession(configurationFileNamed: "Unlock")
        store.resetToDefaultState()
        store.disableDialogs = true
        store.clearTransactions()
    }

    func testDailyGameThenUnlock() throws {
        app.launch()
        tap("Play today's game", shot: "1-home")

        // A wrong guess, then every clue on offer, then give up to see the answer card.
        XCTAssertTrue(app.webViews.staticTexts["Daily #\(dayNumber) · Bird 1 of 10".uppercased()].exists
            || app.webViews.staticTexts["Daily #\(dayNumber) · Bird 1 of 10"].waitForExistence(timeout: 10))
        shoot("2-daily-bird")
        let guess = app.webViews.textFields.firstMatch
        guess.tap()
        guess.typeText("Penguin\n")
        XCTAssertTrue(app.webViews.staticTexts.containing(NSPredicate(format: "label CONTAINS '2 guesses left'")).firstMatch.waitForExistence(timeout: 5))
        tap("Scientific name")
        tap("Give up", shot: "3-clue")
        XCTAssertTrue(button("Next bird").waitForExistence(timeout: 5))
        shoot("4-answer")
        tap("Next bird")
        tap("Finish later")

        // The free version: one region, picked once, with longer rounds locked.
        tap("Practice")
        shoot("5-pick-region")
        tap("Tasmania")
        tap("Use Tasmania")
        XCTAssertTrue(button("Unlock all 16 regions").waitForExistence(timeout: 5))
        shoot("6-free-practice")
        tap("Unlock all 16 regions")
        XCTAssertTrue(app.webViews.buttons.matching(NSPredicate(format: "label CONTAINS '7.99'")).firstMatch.waitForExistence(timeout: 15))
        shoot("7-unlock")
        app.webViews.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Unlock for'")).firstMatch.tap()
        XCTAssertTrue(button("Start practice").waitForExistence(timeout: 20))
        XCTAssertFalse(button("Unlock all 16 regions").exists)
        shoot("8-unlocked-practice")

        // Closing and reopening keeps the purchase and the place in today's game.
        app.terminate()
        app.launch()
        XCTAssertTrue(button("Continue today's game").waitForExistence(timeout: 20))
        XCTAssertFalse(button("See what you get").exists)
        shoot("9-reopened")

        // Not signed in to Game Center in the simulator, so the button has to explain itself or offer sign-in.
        button("Scoreboard").tap()
        sleep(3)
        shoot("10-scoreboard")
    }

    private var dayNumber: Int {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = .current
        let first = calendar.date(from: DateComponents(year: 2026, month: 12, day: 22))!
        return calendar.dateComponents([.day], from: first, to: calendar.startOfDay(for: Date())).day! + 1
    }

    private func button(_ label: String) -> XCUIElement {
        app.webViews.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", label)).firstMatch
    }

    private func tap(_ label: String, shot: String? = nil) {
        XCTAssertTrue(button(label).waitForExistence(timeout: 20), "No button called \(label)")
        if let shot { shoot(shot) }
        button(label).tap()
    }

    private func shoot(_ name: String) {
        let attachment = XCTAttachment(screenshot: app.screenshot())
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
