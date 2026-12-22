import StoreKit
import Capacitor

/// The one-off purchase that unlocks every region. Apple keeps the record of who bought it.
@objc(StorePlugin)
class StorePlugin: CAPPlugin, CAPBridgedPlugin {
    let identifier = "StorePlugin"
    let jsName = "Store"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "status", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "price", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "buy", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "restore", returnType: CAPPluginReturnPromise)
    ]

    /// Must match the product set up in App Store Connect and in Unlock.storekit.
    static let productID = "com.namethatbirb.app.unlock"
    private var updates: Task<Void, Never>?

    override func load() {
        // Purchases that finish outside the buy button, such as after a parent's approval, and refunds.
        updates = Task { [weak self] in
            for await update in Transaction.updates {
                if case .verified(let transaction) = update { await transaction.finish() }
                await MainActor.run { self?.bridge?.triggerWindowJSEvent(eventName: "ntbPlanChange") }
            }
        }
    }

    deinit { updates?.cancel() }

    @objc func status(_ call: CAPPluginCall) {
        Task { call.resolve(await currentStatus()) }
    }

    @objc func price(_ call: CAPPluginCall) {
        Task {
            let product = try? await Product.products(for: [Self.productID]).first
            call.resolve(["price": product?.displayPrice ?? ""])
        }
    }

    @objc func buy(_ call: CAPPluginCall) {
        Task {
            do {
                guard let product = try await Product.products(for: [Self.productID]).first else {
                    return call.reject("The App Store could not be reached. Try again in a moment.")
                }
                var outcome = "cancelled"
                switch try await product.purchase() {
                case .success(.verified(let transaction)):
                    await transaction.finish()
                    outcome = "bought"
                case .success(.unverified):
                    return call.reject("Apple could not confirm this purchase. Try Restore a past purchase.")
                case .pending:
                    outcome = "pending"
                default:
                    break
                }
                var status = await currentStatus()
                status["result"] = outcome
                call.resolve(status)
            } catch {
                call.reject("The purchase did not go through. You have not been charged.")
            }
        }
    }

    @objc func restore(_ call: CAPPluginCall) {
        Task {
            if await !isUnlocked() {
                do { try await AppStore.sync() } catch {
                    if case StoreKitError.userCancelled = error { return call.resolve(await currentStatus()) }
                    return call.reject("The App Store could not be reached. Try again in a moment.")
                }
            }
            call.resolve(await currentStatus())
        }
    }

    private func isUnlocked() async -> Bool {
        for await entitlement in Transaction.currentEntitlements {
            if case .verified(let transaction) = entitlement, transaction.productID == Self.productID, transaction.revocationDate == nil {
                return true
            }
        }
        return false
    }

    private func currentStatus() async -> [String: Any] {
        ["unlocked": await isUnlocked()]
    }
}
