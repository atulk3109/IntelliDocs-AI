
import { useState, useEffect, useRef } from "react";
import {
  BrainCircuit,
  Upload,
  FileText,
  Trash2,
  Send,
  Plus,
  Bot,
  User,
  Clock,
  Loader2,
  Database,
  AlertCircle,
} from "lucide-react";

import ReactMarkdown from "react-markdown";

import {
  getHealth,
  getDocuments,
  uploadDocument,
  askQuestion,
  deleteDocument,
  getConversations,
  getConversation,
  deleteConversation,
} from "./api";

import "./App.css";

function App() {
  const [documents, setDocuments] = useState([]);
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");

  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [online, setOnline] = useState(false);
  const [error, setError] = useState("");

  const [conversationId, setConversationId] = useState(null);
  const [conversations, setConversations] = useState([]);

  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Fetch indexed documents

  const refreshDocuments = async () => {
    const data = await getDocuments();
    setDocuments(data.documents || []);
  };

  // Fetch saved conversations

  const refreshConversations = async () => {
    const data = await getConversations();
    setConversations(data.conversations || []);
  };

  // Initialize application

  useEffect(() => {
    const initialize = async () => {
      try {
        await getHealth();
        setOnline(true);

        await refreshDocuments();
        await refreshConversations();
      } catch {
        setError("Cannot connect to the backend.");
      }
    };

    initialize();
  }, []);

  // Automatically scroll to latest message

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  // Upload PDF document

  const handleUpload = async (event) => {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please select a PDF document.");
      event.target.value = "";
      return;
    }

    setUploading(true);
    setError("");

    try {
      await uploadDocument(file);
      await refreshDocuments();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Failed to upload document."
      );
    } finally {
      setUploading(false);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  };

  // Delete indexed document

  const handleDeleteDocument = async (filename) => {
    if (loading || uploading) return;

    if (!window.confirm(`Delete ${filename}?`)) {
      return;
    }

    try {
      setError("");
      await deleteDocument(filename);
      await refreshDocuments();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to delete document."
      );
    }
  };

  // Start a new conversation

  const handleNewChat = () => {
    if (loading) return;

    setConversationId(null);
    setMessages([]);
    setQuestion("");
    setError("");
  };

  // Restore a saved conversation

  const loadConversation = async (id) => {
    if (loading) return;

    try {
      const data = await getConversation(id);

      setConversationId(id);
      setMessages(data.messages || []);
      setQuestion("");
      setError("");
    } catch {
      setError("Unable to load conversation.");
    }
  };

  // Delete saved conversation

  const handleDeleteConversation = async (id) => {
    if (loading) return;

    if (!window.confirm("Delete this conversation?")) {
      return;
    }

    try {
      await deleteConversation(id);

      if (conversationId === id) {
        setConversationId(null);
        setMessages([]);
        setQuestion("");
      }

      await refreshConversations();
    } catch {
      setError("Unable to delete conversation.");
    }
  };

  // Send question to RAG backend

  const handleSend = async (event) => {
    event?.preventDefault();

    const text = question.trim();

    if (!text || loading || !online) return;

    setError("");
    setQuestion("");
    setLoading(true);

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: text,
      },
    ]);

    try {
      const data = await askQuestion(
        text,
        conversationId
      );

      setConversationId(data.conversation_id);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
          responseTime: data.response_time,
          relevance: data.relevance,
          citationValid: data.citation_valid,
          rewrittenQuestion: data.rewritten_question,
        },
      ]);

      try {
        await refreshConversations();
      } catch {
        setError("Unable to refresh chat history.");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Failed to generate an answer."
      );

      setMessages((previous) => previous.slice(0, -1));
      setQuestion(text);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">

      {/* Sidebar */}

      <aside className="sidebar">

        <div className="brand">
          <BrainCircuit size={30} />

          <div>
            <h2>IntelliDocs AI</h2>
            <p>Enterprise Knowledge Assistant</p>
          </div>
        </div>

        <button
          className="new-chat-btn"
          onClick={handleNewChat}
          disabled={loading}
        >
          <Plus size={18} />
          New Chat
        </button>

        {/* Knowledge base */}

        <div className="section-title">
          <Database size={15} />
          KNOWLEDGE BASE
        </div>

        <input
          type="file"
          accept=".pdf"
          ref={fileInputRef}
          onChange={handleUpload}
          style={{ display: "none" }}
        />

        <button
          className="upload-btn"
          disabled={uploading || loading || !online}
          onClick={() => fileInputRef.current?.click()}
        >
          {uploading ? (
            <Loader2 size={18} className="spin" />
          ) : (
            <Upload size={18} />
          )}

          {uploading ? "Indexing PDF..." : "Upload PDF"}
        </button>

        <div className="document-count">
          {documents.length} indexed document
          {documents.length !== 1 ? "s" : ""}
        </div>

        <div className="document-list">

          {documents.length === 0 && (
            <p className="empty-documents">
              No documents uploaded yet.
            </p>
          )}

          {documents.map((document) => {
            const filename =
              typeof document === "string"
                ? document
                : document.filename || document.name;

            return (
              <div
                className="document-item"
                key={filename}
              >
                <FileText size={17} />

                <span title={filename}>
                  {filename}
                </span>

                <button
                  className="delete-btn"
                  title="Delete document"
                  disabled={loading || uploading}
                  onClick={() =>
                    handleDeleteDocument(filename)
                  }
                >
                  <Trash2 size={15} />
                </button>
              </div>
            );
          })}

        </div>

        {/* Persistent chat history */}

        <div className="section-title">
          <Clock size={15} />
          CHAT HISTORY
        </div>

        <div className="conversation-list">

          {conversations.length === 0 && (
            <p className="empty-documents">
              No previous conversations.
            </p>
          )}

          {conversations.map((chat) => (
            <div
              key={chat.id}
              className={`conversation-item ${
                conversationId === chat.id
                  ? "active"
                  : ""
              }`}
            >
              <button
                className="conversation-title"
                disabled={loading}
                onClick={() =>
                  loadConversation(chat.id)
                }
                title={chat.title}
              >
                {chat.title}
              </button>

              <button
                className="delete-chat"
                disabled={loading}
                onClick={() =>
                  handleDeleteConversation(chat.id)
                }
                title="Delete conversation"
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}

        </div>

        {/* Model information */}

        <div className="model-info">
          <div className="section-title">
            <BrainCircuit size={15} />
            AI ENGINE
          </div>

          <p>LLM: Qwen 2.5 3B</p>
          <p>Embeddings: MiniLM-L6-v2</p>
          <p>Vector DB: Qdrant</p>
          <p>Retrieval: Hybrid + RRF</p>
          <p>Reranker: Cross-Encoder</p>
          <p>Memory: SQLite</p>

          <div className="local-badge">
            Local AI Inference
          </div>
        </div>

      </aside>

      {/* Main chat area */}

      <main className="main-content">

        <header className="chat-header">
          <div>
            <h2>Knowledge Assistant</h2>
            <p>Ask questions about your documents</p>
          </div>

          <div
            className={`status ${
              online ? "online" : "offline"
            }`}
          >
            <span className="status-dot" />

            {online ? "Backend Online" : "Offline"}
          </div>
        </header>

        {/* Error message */}

        {error && (
          <div className="error-banner">
            <AlertCircle size={18} />

            <span>
              {typeof error === "string"
                ? error
                : JSON.stringify(error)}
            </span>

            <button onClick={() => setError("")}>
              ×
            </button>
          </div>
        )}

        {/* Chat messages */}

        <div className="chat-container">

          {messages.length === 0 && (
            <div className="welcome-screen">

              <div className="welcome-icon">
                <BrainCircuit size={65} />
              </div>

              <h1>Welcome to IntelliDocs AI</h1>

              <p>
                Your intelligent, document-grounded
                knowledge assistant.
              </p>

              <p>
                Upload PDF documents and start asking
                questions using our advanced RAG engine.
              </p>

              <div className="feature-grid">

                <div className="feature-card">
                  <Database size={23} />
                  <h3>Hybrid Search</h3>
                  <p>
                    Semantic search combined with
                    BM25 keyword retrieval.
                  </p>
                </div>

                <div className="feature-card">
                  <BrainCircuit size={23} />
                  <h3>AI Reranking</h3>
                  <p>
                    Cross-encoder powered
                    relevance ranking.
                  </p>
                </div>

                <div className="feature-card">
                  <FileText size={23} />
                  <h3>Source Citations</h3>
                  <p>
                    Document-grounded answers
                    with citation checks.
                  </p>
                </div>

                <div className="feature-card">
                  <Clock size={23} />
                  <h3>Conversation Memory</h3>
                  <p>
                    Context-aware follow-ups
                    and persistent chat history.
                  </p>
                </div>

              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`message ${message.role}`}
            >

              <div className="message-avatar">
                {message.role === "user" ? (
                  <User size={20} />
                ) : (
                  <Bot size={20} />
                )}
              </div>

              <div className="message-body">

                <div className="message-name">
                  {message.role === "user"
                    ? "You"
                    : "IntelliDocs AI"}
                </div>

                {/* Retrieval quality indicators */}

                {message.relevance && (
                  <div className="quality-indicators">

                    <span
                      className={`quality ${message.relevance}`}
                    >
                      Retrieval relevance:{" "}
                      {message.relevance}
                    </span>

                    {message.citationValid === true && (
                      <span className="quality high">
                        Citation references checked
                      </span>
                    )}

                    {message.citationValid === false && (
                      <span className="quality insufficient">
                        Citation validation failed
                      </span>
                    )}

                  </div>
                )}

                {/* Rewritten question */}

                {message.rewrittenQuestion &&
                  message.role === "assistant" &&
                  message.rewrittenQuestion !==
                    messages[index - 1]?.content && (
                    <div
                      className="rewritten-question"
                      style={{
                        fontSize: "12px",
                        opacity: 0.7,
                        marginBottom: "10px",
                      }}
                    >
                      Contextual query:{" "}
                      {message.rewrittenQuestion}
                    </div>
                  )}

                {/* Message content */}

                <div className="message-content">

                  {message.role === "assistant" ? (
                    <ReactMarkdown>
                      {message.content}
                    </ReactMarkdown>
                  ) : (
                    <p>{message.content}</p>
                  )}

                </div>

                {/* Retrieved sources */}

                {message.sources?.length > 0 && (
                  <div className="sources">

                    <div className="sources-title">
                      <FileText size={15} />
                      DOCUMENT SOURCES
                    </div>

                    {message.sources.map((source) => (
                      <div
                        className="source-card"
                        key={source.id}
                      >
                        <FileText size={17} />

                        <div className="source-info">

                          <strong>
                            [{source.id}] {source.document}
                          </strong>

                          <span>
                            Page {source.page}
                          </span>

                        </div>

                        {typeof source.score ===
                          "number" && (
                          <span
                            className="score"
                            title="Cross-encoder relevance score"
                          >
                            Rank: {source.score.toFixed(3)}
                          </span>
                        )}

                      </div>
                    ))}

                  </div>
                )}

                {/* Response time */}

                {typeof message.responseTime ===
                  "number" && (
                  <div className="response-time">
                    <Clock size={13} />

                    {message.responseTime.toFixed(2)} seconds
                  </div>
                )}

              </div>
            </div>
          ))}

          {/* Loading animation */}

          {loading && (
            <div className="message assistant">

              <div className="message-avatar">
                <Bot size={20} />
              </div>

              <div className="message-body">

                <div className="message-name">
                  IntelliDocs AI
                </div>

                <div className="loading-message">
                  <Loader2
                    size={18}
                    className="spin"
                  />

                  Searching documents and generating
                  answer...
                </div>

              </div>
            </div>
          )}

          <div ref={messagesEndRef} />

        </div>

        {/* Question input */}

        <div className="input-area">

          <form
            className="input-container"
            onSubmit={handleSend}
          >

            <textarea
              value={question}
              onChange={(event) =>
                setQuestion(event.target.value)
              }
              placeholder="Ask a question about your documents..."
              rows={1}
              disabled={!online || loading}
              onKeyDown={(event) => {
                if (
                  event.key === "Enter" &&
                  !event.shiftKey
                ) {
                  event.preventDefault();
                  handleSend();
                }
              }}
            />

            <button
              className="send-btn"
              type="submit"
              disabled={
                !question.trim() ||
                loading ||
                !online
              }
            >
              {loading ? (
                <Loader2
                  size={20}
                  className="spin"
                />
              ) : (
                <Send size={20} />
              )}
            </button>

          </form>

          <div className="input-footer">
            Powered by Qwen 2.5 · Hybrid RAG ·
            Cross-Encoder · SQLite Memory
          </div>

        </div>

      </main>
    </div>
  );
}

export default App;
