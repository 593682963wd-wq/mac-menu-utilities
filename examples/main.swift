var guardrail = AudioRouteGuard()
let observations: [AudioRouteGuard.Route] = [.preferred, .speaker, .busy, .speaker, .speaker, .speaker, .speaker]
for (second, route) in observations.enumerated() {
    if guardrail.observe(route, session: 1, at: Double(second)) {
        print("Check audio output at t=\(second)s")
    }
}
