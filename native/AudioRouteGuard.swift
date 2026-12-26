/// A decision-only filter. Call once per observation on a single serial queue.
/// Use a monotonic clock in seconds and a stable identifier for the current session.
public struct AudioRouteGuard {
    public enum Route { case preferred, speaker, busy, unknown, changing }

    private var last: (id: Int, tick: Double, route: Route)?
    private var runStart = 0.0
    private var samples = 0
    private var armed = true
    private var suggestions: [Double] = []

    public init() {}

    /// True issues one suggestion. The caller decides whether to act.
    /// This method never opens an audio device, logs events or changes routing.
    public mutating func observe(_ route: Route, session: Int, at tick: Double) -> Bool {
        guard tick.isFinite, tick >= 0, session > 0 else {
            samples = 0
            return false
        }
        if let previous = last, tick <= previous.tick {
            // Never count duplicate or out-of-order callbacks as stable samples.
            samples = 0
            return false
        }
        if let previous = last, previous.id == session, previous.route == route,
           tick - previous.tick <= 8, samples > 0 {
            samples = min(samples + 1, 3)
        } else {
            runStart = tick
            samples = 1
        }
        last = (session, tick, route)
        guard samples == 3, tick - runStart >= 2 else { return false }
        if route == .preferred { armed = true }
        guard route == .speaker, armed else { return false }

        // A stable preferred route must be observed between separate incidents.
        suggestions.removeAll { tick - $0 >= 3600 }
        guard suggestions.count < 2 else { return false }
        if let latest = suggestions.last, tick - latest < 300 { return false }
        suggestions.append(tick)
        armed = false
        return true
    }
}
