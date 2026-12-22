import Foundation

public enum OllamaError: LocalizedError {
    case notLocal, unreachable, badResponse(String)
    public var errorDescription: String? {
        switch self {
        case .notLocal: "The tutor only connects to this Mac (localhost). Change the address in Settings."
        case .unreachable: "Ollama is not running. Open the Ollama app or run `ollama serve`, then try again."
        case .badResponse(let m): "Ollama answered with an error: \(m)"
        }
    }
}

/// Optional tutor. Talks only to loopback, so code never leaves the Mac.
public struct OllamaClient: Sendable {
    let base: URL
    let session: URLSession

    public init(endpoint: String, session: URLSession = .shared) throws {
        guard let url = URL(string: endpoint.trimmingCharacters(in: .whitespaces)), url.scheme == "http" || url.scheme == "https",
              ["localhost", "127.0.0.1", "::1", "[::1]"].contains(url.host() ?? "") else { throw OllamaError.notLocal }
        base = url
        self.session = session
    }

    public func models() async throws -> [String] {
        struct Tags: Decodable { struct Model: Decodable { let name: String }; let models: [Model] }
        var request = URLRequest(url: base.appendingPathComponent("api/tags"))
        request.timeoutInterval = 5
        return try await send(request, as: Tags.self).models.map(\.name).sorted()
    }

    struct Message: Codable { let role: String; let content: String }
    struct ChatRequest: Encodable { let model: String; let messages: [Message]; let stream: Bool }

    public func ask(model: String, question: String, problem: String, code: String, failure: String) async throws -> String {
        struct Reply: Decodable { let message: Message }
        let system = "You are a patient Python 3 tutor for a programmer who is new to Python. Give a short hint first. Point at the exact line. Do not write the full solution unless asked."
        let user = "Problem:\n\(problem)\n\nMy code:\n```python\n\(code)\n```\n\nLatest result:\n\(failure)\n\nQuestion: \(question)"
        var request = URLRequest(url: base.appendingPathComponent("api/chat"))
        request.httpMethod = "POST"
        request.timeoutInterval = 180
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONEncoder().encode(ChatRequest(
            model: model, messages: [.init(role: "system", content: system), .init(role: "user", content: user)], stream: false))
        return try await send(request, as: Reply.self).message.content
    }

    private func send<T: Decodable>(_ request: URLRequest, as type: T.Type) async throws -> T {
        let data: Data, response: URLResponse
        do { (data, response) = try await session.data(for: request) }
        catch is CancellationError { throw CancellationError() }
        catch { throw OllamaError.unreachable }
        guard (response as? HTTPURLResponse)?.statusCode == 200, let value = try? JSONDecoder().decode(type, from: data) else {
            throw OllamaError.badResponse(String(decoding: data.prefix(300), as: UTF8.self))
        }
        return value
    }
}
