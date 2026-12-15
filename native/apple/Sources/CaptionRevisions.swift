import SwiftUI
import CryptoKit

private struct CaptionHistory:Decodable {
    struct Cue:Decodable,Identifiable {
        let ordinal,start_ms,end_ms:Int
        let text:String
        var id:Int { ordinal }
    }
    struct Revision:Decodable,Identifiable {
        let revision,bytes:Int
        let sha256,mime,origin,language_origin,created_at:String
        let language:String?
        let cues:[Cue]?
        var id:Int { revision }
    }
    struct Artifact:Decodable {
        let format,mime,sha256,data,filename:String
        let bytes:Int
    }
    let workspace_id,actor_id,job_id:UUID
    let source_token,source_sha256,generated_sha256,expires_at,head_sha256:String
    let version,head_revision:Int
    let history:[Revision]
    let selected:Revision?
    let export:Artifact?
}

struct CaptionRevisions:View {
    let api:NativeAPI
    let workspace,actor,job:UUID
    let generatedDigest,sourceToken,sourceDigest:String
    let export:(Data,String)->Void
    @State private var history:CaptionHistory?
    @State private var drafts:[String]=[]
    @State private var language=""
    @State private var format="srt"
    @State private var saveConsent=false
    @State private var eraseConsent=false
    @State private var busy=false
    @State private var uncertain=false
    @State private var notice=""
    @State private var prepared:(Data,String)?
    @State private var epoch=UUID()

    var body:some View {
        DisclosureGroup("Caption text revisions and private export") {
            Text("Generated timestamps remain unchanged. Edited text is labelled user-edited and does not verify subtitle alignment. Regeneration requires a separately approved media job.")
            Button("Load current caption head") { Task { await send("read") } }
            Button("Load revision metadata only") { Task { await send("history") } }
            Text(notice)
            if let current=history {
                Text("History version \(current.version) · Current revision \(current.head_revision) · Expires \(current.expires_at)")
                DisclosureGroup("Source and original receipt") {
                    Text("Source version: "+current.source_token).textSelection(.enabled)
                    Text("Source SHA-256: "+current.source_sha256).textSelection(.enabled)
                    Text("Generated SHA-256: "+current.generated_sha256).textSelection(.enabled)
                    Text("Head SHA-256: "+current.head_sha256).textSelection(.enabled)
                }
                ForEach(current.history) { item in
                    Text("Revision \(item.revision) · "+(item.origin=="generated" ? "Generated original" : "User-edited text"))
                    Text(item.created_at+" · "+(item.language ?? "Language unspecified")+" · "+item.language_origin.replacingOccurrences(of:"_",with:" "))
                    Button("Read revision \(item.revision)") { Task { await send("read",revision:item.revision) } }
                }
                if let selected=current.selected,let cues=selected.cues {
                    let editable=selected.revision==current.head_revision && selected.sha256==current.head_sha256 && current.version<63 && !uncertain
                    Text("Selected revision \(selected.revision) · "+(selected.origin=="generated" ? "Generated original" : "User-edited text"))
                    if !editable { Text("This revision is read-only. Load the current head to prepare an edit when the retained history permits it.") }
                    ForEach(cues) { cue in
                        Text("Cue \(cue.ordinal) · \(cue.start_ms)–\(cue.end_ms) ms (fixed)")
                        TextField("Caption text for cue \(cue.ordinal)",text:Binding(
                            get:{drafts.indices.contains(cue.ordinal-1) ? drafts[cue.ordinal-1] : cue.text},
                            set:{value in if drafts.indices.contains(cue.ordinal-1) { drafts[cue.ordinal-1]=value;saveConsent=false }}
                        )).disabled(!editable)
                    }
                    Text("Each cue permits one printable line, up to 384 UTF-8 bytes, without caption markup.")
                    TextField("Language supplied by you (optional, e.g. en or ta-IN)",text:$language)
                        .disabled(!editable).onChange(of:language){_ in saveConsent=false}
                    Picker("Revision format",selection:$format) { Text("SRT").tag("srt");Text("WebVTT").tag("vtt") }
                        .disabled(!editable).onChange(of:format){_ in saveConsent=false}
                    Toggle("Save this exact text and language as a new immutable revision with the displayed timestamps",isOn:$saveConsent).disabled(!editable)
                    Button("Save user-edited revision") { Task { await send("append") } }
                        .disabled(!editable || !saveConsent || !validDrafts || !validLanguage)
                    Button("Prepare private SRT export") { Task { await send("read",revision:selected.revision,exportFormat:"srt") } }
                    Button("Prepare private WebVTT export") { Task { await send("read",revision:selected.revision,exportFormat:"vtt") } }
                }
                if current.head_revision>0 {
                    Text("Erasing edited history removes all user-edited revisions. The generated original and parent media job have separate deletion controls.")
                    Toggle("Permanently erase this edited caption history",isOn:$eraseConsent).disabled(uncertain)
                    Button("Erase edited revisions",role:.destructive) { Task { await send("erase") } }
                        .disabled(!eraseConsent || uncertain)
                }
                if current.version>=63 { Text("The edit limit has been reached. Any remaining edited history can still be erased.") }
            }
            if let (bytes,name)=prepared { Button("Export verified "+name) { export(bytes,name) } }
        }.disabled(busy).onDisappear { invalidate() }.onChange(of:workspace) { _ in invalidate() }
    }

    private var validDrafts:Bool {
        !drafts.isEmpty && drafts.allSatisfy { value in
            !value.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty && value.utf8.count<=384 && !value.contains("-->") &&
            value.rangeOfCharacter(from:CharacterSet.controlCharacters.union(CharacterSet(charactersIn:"<>&")))==nil
        }
    }

    private var validLanguage:Bool {
        let value=language.trimmingCharacters(in:.whitespacesAndNewlines)
        return value.isEmpty || value.range(of:"^[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8}){0,3}$",options:.regularExpression) != nil
    }

    private func invalidate() {
        epoch=UUID();history=nil;drafts=[];language="";prepared=nil;notice=""
        busy=false;uncertain=false;saveConsent=false;eraseConsent=false
    }

    @MainActor private func send(_ action:String,revision:Int?=nil,exportFormat:String?=nil) async {
        guard !busy,["history","read","append","erase"].contains(action) else { return }
        let mutation=action=="append" || action=="erase"
        let reviewed=history,selected=history?.selected
        let edited=drafts,userLanguage=language.trimmingCharacters(in:.whitespacesAndNewlines),selectedFormat=format
        if action=="append" {
            guard let reviewed,let selected,reviewed.version<63,!uncertain,saveConsent,validDrafts,validLanguage,
                  selected.revision==reviewed.head_revision,selected.sha256==reviewed.head_sha256,
                  selected.cues?.count==edited.count else { return }
        }
        if action=="erase" {
            guard let reviewed,reviewed.head_revision>0,reviewed.version<64,!uncertain,eraseConsent else { return }
        }
        let requestEpoch=epoch
        busy=true;prepared=nil;saveConsent=false;eraseConsent=false
        notice="Contacting private caption history…"
        defer { if epoch==requestEpoch { busy=false } }
        do {
            guard try await api.approvalIdentity()==actor,epoch==requestEpoch,!Task.isCancelled else { throw APIError.denied }
            var body:[String:Any]=["operation":"caption_revisions","action":action,"job_id":job.uuidString.lowercased(),"consent":mutation]
            if mutation,let reviewed { body["expected_version"]=reviewed.version;body["expected_sha256"]=reviewed.head_sha256 }
            if action=="append" {
                body["format"]=selectedFormat;body["language"]=userLanguage.isEmpty ? NSNull() as Any : userLanguage as Any
                body["edits"]=edited.enumerated().map{["ordinal":$0.offset+1,"text":$0.element] as [String:Any]}
            }
            if let revision { body["revision"]=revision }
            if let exportFormat { body["format"]=exportFormat }
            let data=try await api.templateCommand(workspace,actor,"workflow",body)
            let result=try JSONDecoder().decode(CaptionHistory.self,from:data)
            guard epoch==requestEpoch,!Task.isCancelled else { return }
            guard try await api.approvalIdentity()==actor else { throw APIError.denied }
            guard epoch==requestEpoch,!Task.isCancelled else { return }
            try validate(result)
            if let revision {
                guard let expected=reviewed?.history.first(where:{$0.revision==revision}),
                      result.selected?.revision==revision,result.selected?.sha256==expected.sha256 else { throw APIError.invalidResponse }
            }
            if action=="append" {
                guard let reviewed,let old=selected?.cues,let updated=result.selected,let cues=updated.cues,
                      result.version==reviewed.version+1,result.head_revision==result.version,
                      updated.revision==result.head_revision,updated.origin=="user_edited",updated.sha256==result.head_sha256,
                      updated.language==(userLanguage.isEmpty ? nil : userLanguage),cues.count==old.count,
                      cues.enumerated().allSatisfy({index,cue in cue.ordinal==old[index].ordinal && cue.start_ms==old[index].start_ms &&
                          cue.end_ms==old[index].end_ms && cue.text==edited[index]}) else { throw APIError.invalidResponse }
            } else if action=="erase" {
                guard let reviewed,result.version==reviewed.version+1,result.head_revision==0,
                      result.head_sha256==generatedDigest,result.history.count==1,
                      result.selected==nil || result.selected?.revision==0 else { throw APIError.invalidResponse }
            } else if action=="read",revision==nil,result.selected?.revision != result.head_revision { throw APIError.invalidResponse }
            if action=="history",result.selected != nil || result.export != nil { throw APIError.invalidResponse }
            if let exportFormat {
                guard let artifact=result.export,artifact.format==exportFormat,let bytes=Data(base64Encoded:artifact.data),
                      (44...16384).contains(bytes.count),bytes.count==artifact.bytes,
                      artifact.mime==(exportFormat=="srt" ? "application/x-subrip" : "text/vtt"),
                      SHA256.hash(data:bytes).map({String(format:"%02x",$0)}).joined()==artifact.sha256,
                      artifact.filename=="thinkframe-captions-"+job.uuidString.lowercased()+"-r"+String(result.selected?.revision ?? -1)+"."+exportFormat else { throw APIError.invalidResponse }
                prepared=(bytes,artifact.filename)
            }
            history=result;uncertain=false;drafts=result.selected?.cues?.map(\.text) ?? []
            language=result.selected?.origin=="user_edited" ? result.selected?.language ?? "" : ""
            format=result.selected?.mime=="text/vtt" ? "vtt" : "srt"
            notice=action=="append" ? "Immutable user-edited revision saved. History refreshed from the server." :
                action=="erase" ? "Edited history erased. The generated original retains its source-access and retention controls." :
                exportFormat != nil ? "Authenticated export digest verified." :
                action=="history" ? "Revision metadata loaded. Reading caption text still requires current source access." : "Authoritative caption history loaded."
        } catch {
            if epoch==requestEpoch {
                if mutation { uncertain=true }
                notice=mutation ? "Caption operation unconfirmed or history changed. Reload current metadata before another change. No retry was sent." :
                    "Caption read unavailable. Load revision metadata to review or erase retained edits. No content was changed."
            }
        }
    }

    private func validate(_ value:CaptionHistory) throws {
        guard value.workspace_id==workspace,value.actor_id==actor,value.job_id==job,
              value.source_token==sourceToken,value.source_sha256==sourceDigest,value.generated_sha256==generatedDigest,
              (0...64).contains(value.version),(0...value.version).contains(value.head_revision),
              (1...65).contains(value.history.count),Set(value.history.map(\.revision)).count==value.history.count,
              value.history.contains(where:{$0.revision==0 && $0.sha256==generatedDigest && $0.origin=="generated"}),
              value.history.contains(where:{$0.revision==value.head_revision && $0.sha256==value.head_sha256}),
              value.history.allSatisfy({(0...value.version).contains($0.revision) && ($0.revision==0)==($0.origin=="generated") &&
                  ["generated","user_edited"].contains($0.origin) && ["application/x-subrip","text/vtt"].contains($0.mime) &&
                  ["model_reported","user_supplied","unspecified"].contains($0.language_origin) && (44...16384).contains($0.bytes)}) else { throw APIError.invalidResponse }
        if let selected=value.selected {
            guard let cues=selected.cues,(1...128).contains(cues.count),value.export != nil,
                  value.history.contains(where:{$0.revision==selected.revision && $0.sha256==selected.sha256 &&
                      $0.mime==selected.mime && $0.origin==selected.origin && $0.language==selected.language && $0.language_origin==selected.language_origin}),
                  cues.enumerated().allSatisfy({index,cue in cue.ordinal==index+1 && cue.start_ms>=0 && cue.end_ms>cue.start_ms && cue.end_ms<=120000 &&
                      (index==0 || cue.start_ms>=cues[index-1].end_ms) && !cue.text.isEmpty && cue.text.utf8.count<=384}) else { throw APIError.invalidResponse }
        } else if value.export != nil { throw APIError.invalidResponse }
    }
}
