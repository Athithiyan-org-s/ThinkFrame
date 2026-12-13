import SwiftUI

private struct BoardPage: Decodable {
    struct Project: Decodable, Identifiable {
        let id, owner_id: UUID
        let name: String
        let revision: Int
    }
    struct Work: Decodable, Identifiable {
        let id, assigned: UUID
        let title, state: String
        let due: String?
    }
    struct Edit: Decodable, Identifiable {
        let id, author, artifact, proposer: UUID
        let version: Int
        let replacement: String
    }
    let edits: [Edit]?
    let actor_id, workspace_id: UUID
    let boards: [Project]
    let members: [UUID]?
    let tasks: [Work]?
    let artifacts: [StudioAsset]?

    func validate(_ workspace: UUID, _ actor: UUID, _ id: UUID?) throws {
        guard workspace_id == workspace, actor_id == actor, boards.count <= 100,
              Set(boards.map(\.id)).count == boards.count else { throw APIError.invalidResponse }
        if let id {
            guard boards.count == 1, let row = boards.first, row.id == id,
                  let members, members.count <= 25, members.contains(actor), members.contains(row.owner_id),
                  (edits ?? []).count <= 12, (edits ?? []).allSatisfy({
                      ($0.author == actor || $0.proposer == actor) && members.contains($0.proposer) && members.contains($0.author)
                  }),
                  let tasks, tasks.count <= 100, tasks.allSatisfy({members.contains($0.assigned)}),
                  let artifacts, artifacts.count <= 20, artifacts.allSatisfy({
                      $0.kind == "artifact" && $0.workspace_id == workspace && members.contains($0.actor_id)
                  }) else { throw APIError.invalidResponse }
        }
    }
}

struct Boards: View {
    let api: NativeAPI
    let workspace: UUID
    @State private var page: BoardPage?
    @State private var busy = false
    @State private var notice = ""
    @State private var title = ""
    @State private var assignee: UUID?

    @State private var name = ""
    @State private var member = ""
    @State private var due = ""
    @State private var library: [StudioAsset] = []
    @State private var offset = 0
    @State private var confirmation: Pending?

    private struct Pending: Identifiable {
        let id = UUID()
        let project: BoardPage.Project
        let message, action: String
        let fields: [String:Any]
    }

    var body: some View {
        Form {
            Button("All projects") { Task { await load() } }
            if busy { ProgressView() }
            if !notice.isEmpty { Text(notice) }
            if let page {
                if let members = page.members, let project = page.boards.first {
                    Section(project.name) {
                        Button("Refresh") { Task { await load(project.id) } }
                        if project.owner_id == page.actor_id {
                            administration(project, members)
                        }
                        TextField("New task",text:$title)
                        TextField("Optional due date YYYY-MM-DD",text:$due)
                        Picker("Assigned to",selection:$assignee) {
                            ForEach(members,id:\.self) { id in
                                Text(id == page.actor_id ? "Me" : id.uuidString).tag(Optional(id))
                            }
                        }
                        Button("Add task") {
                            if let assignee {
                                var values = ["title":title,"person":assignee.uuidString.lowercased()]
                                if !due.isEmpty { values["due"]=due }
                                change(project, "task", values)
                            }
                        }.disabled(title.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty || title.count > 200)
                    }
                    Section("Tasks") {
                        ForEach(page.tasks ?? []) { work in
                            VStack(alignment:.leading) {
                                Text(work.title).bold()
                                Text(work.state + " · " + (work.assigned == page.actor_id ? "Me" : work.assigned.uuidString))
                                if let date = work.due { Text("Due " + date) }
                                if work.assigned == page.actor_id || page.actor_id == project.owner_id {
                                    Menu("Task actions") {
                                        Button("Discard task",role:.destructive) {
                                            ask(project,"Discard " + work.title + "?","discard",["item":work.id.uuidString.lowercased()])
                                        }
                                        ForEach(["planned","active","done"].filter { $0 != work.state },id:\.self) { state in
                                            Button(state) {
                                                change(project,"move",["item":work.id.uuidString.lowercased(),"state":state])
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    sharing(page,project)
                } else {
                    TextField("Project name",text:$name)
                    Button("Create project") {
                        Task { await load(UUID(),"create",["title":name]) }
                    }.disabled(!validName)
                    ForEach(page.boards) { project in
                        Button(project.name) { Task { await load(project.id) } }
                    }
                }
            }
        }.navigationTitle("Projects").disabled(busy).task { await load() }
        .alert(item:$confirmation){ request in
            Alert(title:Text(request.project.name),message:Text(request.message),
                  primaryButton:.default(Text("Confirm")){
                    change(request.project,request.action,request.fields)
                  },secondaryButton:.cancel())
        }
    }

    private var validName: Bool {
        !name.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && name.count <= 80
    }

    private func ask(_ project: BoardPage.Project,_ message:String,_ action:String,_ fields:[String:Any]) {
        confirmation=Pending(project:project,message:message,action:action,fields:fields)
    }

    @ViewBuilder private func administration(_ project:BoardPage.Project,_ people:[UUID]) -> some View {
        DisclosureGroup("Manage project") {
            TextField("Project name",text:$name)
            Button("Rename") { change(project,"rename",["title":name]) }.disabled(!validName)
            TextField("Workspace member UUID",text:$member)
            Button("Add member") {
                if let id=UUID(uuidString:member) {
                    ask(project,"Give " + member + " access to tasks and all shared versions?","add",["person":id.uuidString.lowercased()])
                }
            }.disabled(UUID(uuidString:member)==nil)
            ForEach(people.filter{$0 != project.owner_id},id:\.self){ id in
                Button("Remove " + id.uuidString, role:.destructive){
                    ask(project,"Remove this member and their shared versions? Their tasks return to you.","remove",["person":id.uuidString.lowercased()])
                }
            }
            Button("Delete project",role:.destructive){
                ask(project,"Delete this board, tasks and sharing links? Your private versions remain.","delete",[:])
            }
        }.buttonStyle(.borderless)
    }

    @ViewBuilder private func sharing(_ page:BoardPage,_ project:BoardPage.Project) -> some View {
        Section("My private versions") {
            Button("Browse latest") { browse(page,0) }
            ForEach(library,id:\.key) { row in
                DisclosureGroup(row.project + " / " + row.title + " · v" + String(row.revision)) {
                    Text(row.content.studio)
                    Text(verbatim:row.content.text).textSelection(.enabled)
                    Button("Share this version") {
                        ask(project,"Share this saved version, title and label with current and future members of " + project.name + "? Copies may persist.","share",
                            ["item":row.id.uuidString.lowercased(),"version":row.revision,"consent":true])
                    }
                }
            }
            if offset>0 { Button("Previous") { browse(page,offset-30) } }
            if library.count==30 && offset<30000 { Button("Next") { browse(page,offset+30) } }
        }
        Section("Shared versions") {
            ForEach(page.artifacts ?? [],id:\.boardKey) { row in
                let proposals=(page.edits ?? []).filter{$0.artifact==row.id && $0.author==row.actor_id && $0.version==row.revision}
                DisclosureGroup(row.title + " · v" + String(row.revision)) {
                    Text(row.content.studio + " · " + row.actor_id.uuidString)
                    Text(verbatim:row.content.text).textSelection(.enabled)
                    if row.actor_id != page.actor_id && proposals.isEmpty {
                        Suggestion(text:row.content.text) { replacement in
                            ask(project,"Send this replacement to the author? They may share it on the board.","propose",
                                ["item":row.id.uuidString.lowercased(),"person":row.actor_id.uuidString.lowercased(),
                                 "version":row.revision,"replacement":replacement,"consent":true])
                        }.id(row.boardKey)
                    }
                    ForEach(proposals){ edit in
                        Text("Proposed by " + edit.proposer.uuidString)
                        Text(verbatim:edit.replacement).textSelection(.enabled)
                        if edit.author==page.actor_id {
                            Button("Accept and publish") {
                                ask(project,"Save this as your next private version and publish to the board? Other proposals close.","accept",
                                    ["item":edit.id.uuidString.lowercased(),"consent":true])
                            }
                        }
                        Button(edit.author==page.actor_id ? "Reject proposal":"Withdraw proposal"){
                            change(project,"dismiss",["item":edit.id.uuidString.lowercased(),"consent":true])
                        }
                    }
                    if page.actor_id==row.actor_id || page.actor_id==project.owner_id {
                        Button("Withdraw shared version"){
                            ask(project,"Remove this shared link? Existing copies may remain.","withdraw",
                                ["item":row.id.uuidString.lowercased(),"person":row.actor_id.uuidString.lowercased()])
                        }
                    }
                }.buttonStyle(.borderless)
            }
        }
    }

    private func browse(_ page:BoardPage,_ start:Int){
        guard !busy else { return }
        busy=true;notice="";library=[]
        Task { @MainActor in
            defer { busy=false }
            do {
                let data=try await api.artifactRequest(workspace:workspace,actor:page.actor_id,values:["operation":"browse","offset":start])
                let rows=try JSONDecoder().decode([StudioAsset].self,from:data)
                guard rows.count<=30,rows.allSatisfy({$0.actor_id==page.actor_id && $0.workspace_id==workspace && $0.kind=="artifact"})
                    else { throw APIError.invalidResponse }
                library=rows;offset=start
                if rows.isEmpty { notice="No more saved versions." }
            } catch { notice="Private library unavailable." }
        }
    }

    private func change(_ project: BoardPage.Project, _ action:String, _ fields:[String:Any]) {
        var command = fields
        command["revision"] = project.revision
        Task { await load(project.id, action, command) }
    }

    @MainActor private func load(_ board: UUID? = nil, _ action: String = "read", _ fields:[String:Any] = [:]) async {
        guard !busy else { return }
        busy = true; notice = ""
        let identity = page?.actor_id
        page = nil; library=[]; offset=0; confirmation=nil
        defer { busy = false }
        do {
            var command = fields
            command["operation"] = "board"
            command["action"] = board == nil ? "list" : action
            command["board"] = board?.uuidString.lowercased()
            let actor: UUID
            if let identity { actor = identity } else { actor = try await api.approvalIdentity() }
            let data = try await api.artifactRequest(workspace:workspace,actor:actor,values:command)
            let result = try JSONDecoder().decode(BoardPage.self,from:data)
            try result.validate(workspace,actor,action=="delete" ? nil:board)
            member="";due="";name=result.members == nil ? "" : (result.boards.first?.name ?? "")
            title = ""; assignee = actor; page = result
            if result.boards.isEmpty { notice = "No shared projects." }
        } catch { notice = "Project unavailable or change unconfirmed. Reload all projects." }
    }
}

private extension StudioAsset {
    var boardKey: String { actor_id.uuidString + key }
}

private struct Suggestion: View {
    @State var text:String
    let send:(String)->Void
    var body:some View {
        DisclosureGroup("Suggest changes") {
            TextField("Proposed replacement",text:$text,axis:.vertical).lineLimit(4...14)
            Button("Propose revision"){ send(text) }
                .disabled(text.utf8.count>12000 || text.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty)
        }
    }
}
