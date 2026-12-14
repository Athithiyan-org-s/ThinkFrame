import SwiftUI

private struct RouteReport: Decodable {
    struct Candidate: Decodable {
        let model, provider, state, reason: String
        let decision, prompt, destination, health, allocation: String?
        let context, slots, remaining, input_bound, max_output: Int?
        let context_state: String?
        let context_input_bound, context_output_reserved, context_remaining, registered_output_ceiling: Int?
        let context_profile: ContextProfile?
        struct ContextProfile: Decodable {
            let engine: String
            let advertised, configured, loaded, effective, slots: Int
        }
        let deployment: Deployment?
        struct Deployment: Decodable {
            let device_identity, revision, artifact_digest, engine: String
        }
    }
    struct Capability: Decodable { let name, state, reason: String }
    struct Entry: Decodable, Identifiable {
        let id: UUID
        let model, state, created_at, available_at: String
        let source_id, root_id: UUID?
        let revision: Int?
        struct Budget:Decodable { let stopped_at:String?; let graph_requested:Bool? }
        let budget:Budget?
    }
    struct GraphNode: Decodable, Identifiable {
        let id, action, objective, state: String
        let after: [String]
        let max_output: Int
        let ready: Bool
        let job_id: UUID?
    }
    let graph_digest: String?
    let nodes: [GraphNode]?
    let workspace_id, actor_id, id: UUID
    let decision, state, strategy, reason: String?
    let routes: [Candidate]?
    let capabilities: [Capability]?
    let history: [Entry]?
}

struct ObjectiveRouting: View {
    let api: NativeAPI
    let workspace: UUID
    @State private var objective = ""
    @State private var joinReleased = false
    @State private var graphOutline = false
    @State private var reviewedBody: [String:Any]?
    @State private var reviewedChannel = "routes"
    @State private var source = ""
    @State private var stopping:UUID?
    @State private var preference = "local"
    @State private var ceiling = ""
    @State private var output = 256
    @State private var seconds = 300
    @State private var delay = 0
    @State private var busy = false
    @State private var report: RouteReport?
    @State private var notice = ""

    var body: some View {
        Form {
            if let snapshot = report {
                Button("Change objective or route") { report = nil; notice = "" }
                if let strategy = snapshot.strategy { Text(strategy + " · " + (snapshot.reason ?? "")) }
                if let nodes=snapshot.nodes {
                    Section("Reviewed graph · "+(snapshot.state ?? "")) {
                        Text("Binding a plan grants no inference permission. Each node needs separate review.")
                        ForEach(nodes) { node in
                            Text(node.id+" · "+node.action+" · "+node.state)
                            Text(node.objective).textSelection(.enabled)
                            Text("Dependencies: "+(node.after.isEmpty ? "Planner release" : node.after.joined(separator:", ")))
                            if let job=node.job_id { Text(job.uuidString).textSelection(.enabled) }
                            if node.ready, let proof=snapshot.graph_digest {
                                Button("Preview exact node route") {
                                    Task { await send("preview", graphRoot:snapshot.id, node:node.id, planDigest:proof) }
                                }
                            }
                        }
                        if snapshot.state=="review",let proof=snapshot.graph_digest {
                            Button("Bind this reviewed plan (no inference)") {
                                Task { await send("bind_graph",root:snapshot.id,planDigest:proof) }
                            }
                        }
                        Button("Refresh graph") { Task { await send("graph",root:snapshot.id) } }
                    }
                }
                ForEach(Array((snapshot.routes ?? []).enumerated()), id: \.offset) { _, route in
                    Section(route.model) {
                        Text(route.state + " · " + route.reason)
                        if let allocation = route.allocation { Text(allocation) }
                        if let deployment = route.deployment {
                            Text([deployment.engine, deployment.revision, deployment.device_identity,
                                  deployment.artifact_digest, route.health ?? ""].joined(separator: " · "))
                        }
                        if route.provider=="local" {
                            Text("Context: "+(route.context_state ?? "unavailable"))
                            if let p=route.context_profile, let input=route.context_input_bound,
                               let reserved=route.context_output_reserved, let remaining=route.context_remaining,
                               let ceiling=route.registered_output_ceiling {
                                Text("Advertised \(p.advertised) · configured \(p.configured) · loaded \(p.loaded) · usable \(p.effective) tokens")
                                Text("Input bound \(input) · reserved output \(reserved) · remaining \(remaining) · registered output ceiling \(ceiling)")
                            }
                        } else if let n = route.context { Text("Context \(n) · Output \(route.max_output ?? output)") }
                        if let n = route.slots { Text("Configured slots \(n)") }
                        if let n = route.remaining { Text("Remaining requests \(n)") }
                        if let digest = route.decision, let prompt = route.prompt {
                            Text(route.destination ?? "")
                            Text(prompt).textSelection(.enabled)
                            Button(route.provider == "gemini" ? "Authorize this transfer to Gemini" : "Confirm local execution") {
                                Task { await send("submit", digest) }
                            }
                        }
                    }
                }
                Section("Capabilities") {
                    ForEach(snapshot.capabilities ?? [], id: \.name) { Text($0.name + " · " + $0.state + " · " + $0.reason) }
                }
                Section("Recent decisions") {
                    ForEach(snapshot.history ?? []) { entry in
                        Text(entry.model + " · " + entry.state + " · " + entry.created_at)
                        Text("Eligible from "+entry.available_at)
                        Text(entry.id.uuidString).textSelection(.enabled)
                        if let root = entry.root_id {
                            Text("Root \(root.uuidString) · revision \(entry.revision ?? 0)").textSelection(.enabled)
                        }
                        if let root=entry.root_id,entry.budget?.graph_requested==true {
                            Button("Review graph") { Task { await send("graph",root:root) } }
                        }
                        if let root=entry.root_id,entry.budget?.stopped_at == nil {
                            if stopping==root {
                                Button("Confirm stopping all local and hosted branches",role:.destructive){
                                    Task { await send("stop",root:root) }
                                }
                                Button("Keep running"){ stopping=nil }
                            } else {
                                Button("Stop objective"){ stopping=root }
                            }
                        }
                        if entry.state == "succeeded" && entry.budget?.stopped_at == nil {
                            Button("Select source for a new preview") {
                                if preference == "hosted" { preference = "gemini" }
                                source = entry.id.uuidString.lowercased(); report = nil; objective = ""
                            }
                        }
                    }
                }
            } else {
                TextField("Objective", text: $objective)
                Toggle("Draft a private model-generated graph",isOn:$graphOutline)
                TextField("Routed run or workflow occurrence ID", text: $source)
                    .onChange(of: source) { value in if !value.isEmpty && preference == "hosted" { preference = "gemini" } }
                Picker("Route policy", selection: $preference) {
                    Text("Local only").tag("local")
                    Text("Both, prefer local").tag("auto")
                    Text("Both, prefer Gemini").tag("gemini")
                    if source.isEmpty { Text("Gemini only").tag("hosted") }
                }
                if !source.isEmpty && preference=="local" {
                    Toggle("Synthesize with up to three released sibling branches",isOn:$joinReleased)
                }
                Stepper("Output tokens \(output)", value: $output, in: 1...512)
                Stepper("Delay after approval \(delay) seconds",value:$delay,in:0...180,step:5)
                Stepper("Deadline including delay \(seconds) seconds", value: $seconds, in: 30...300, step: 5)
                TextField("Hosted ceiling for root or next allocation", text: $ceiling)
                Button("Preview exact request") { Task { await send("preview") } }.disabled(objective.isEmpty)
            }
            Button("Refresh history and capabilities") { Task { await send("history") } }
            Text(notice)
        }.disabled(busy).navigationTitle("Objective routing")
    }

    @MainActor private func send(_ operation: String, _ digest: String? = nil, root: UUID? = nil, graphRoot: UUID? = nil, node: String? = nil, planDigest: String? = nil) async {
        guard !busy else { return }
        busy = true
        stopping = nil
        defer { busy = false }
        let previous = report
        report = nil
        do {
            let actor = try await api.approvalIdentity()
            let id = root ?? (digest == nil ? UUID() : previous?.id)
            guard let id, (root == nil && digest == nil) || previous?.actor_id == actor else { throw APIError.denied }
            var body: [String:Any] = ["operation":operation,"id":id.uuidString.lowercased(),
               "objective":objective,"preference":preference == "hosted" ? "gemini" : preference,
               "seconds":seconds,"delay":delay,"max_output":output,"graph_outline":graphOutline]
            if !source.isEmpty && operation != "history" && root == nil {
                body["source_id"] = source
                body["join_released"] = preference=="local" && joinReleased
            }
            if !ceiling.isEmpty && root == nil {
                guard let parsed = Int(ceiling) else { throw APIError.invalidResponse }
                body["aggregate_total_limit"] = parsed
            }
            var channel = preference == "hosted" && source.isEmpty ? "hostedRoutes" : (preference == "local" && source.isEmpty ? "localRoutes" : "routes")
            if operation=="history" { body=["operation":"history","id":id.uuidString.lowercased()] }
            if let root {
                body=["operation":operation,"id":root.uuidString.lowercased(),"consent":operation=="stop" || operation=="bind_graph"]
                if let planDigest { body["graph_digest"]=planDigest }
                channel="routes"
            } else if let graphRoot,let node,let planDigest {
                body=["operation":"preview","id":id.uuidString.lowercased(),"graph_root":graphRoot.uuidString.lowercased(),"graph_node":node,"graph_digest":planDigest]
                channel="routes"
            }
            if let digest {
                guard var saved=reviewedBody else { throw APIError.denied }
                saved["operation"]="submit";saved["decision"]=digest;saved["consent"]=true
                body=saved;channel=reviewedChannel
            }
            let data = try await api.templateCommand(workspace, actor, channel, body)
            let result = try JSONDecoder().decode(RouteReport.self, from:data)
            guard result.id == id, result.actor_id == actor, result.workspace_id == workspace,
                  result.decision == digest else { throw APIError.invalidResponse }
            if operation=="stop" {notice="Stop requested. Sent requests still require settlement."}
            else if digest == nil {
                if operation=="preview" {reviewedBody=body;reviewedChannel=channel}
                report = result; notice = ""
            }
            else { notice = id.uuidString + " · " + (result.state ?? "") + ". See run history for activity and cancellation." }
        } catch { notice = "Route unavailable or changed. Check history before resubmitting." }
    }
}
