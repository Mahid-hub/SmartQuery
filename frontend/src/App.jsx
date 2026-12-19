import { useMemo, useState } from "react";
import Sidebar from "./components/Sidebar";
import ChatHeader from "./components/ChatHeader";
import WelcomeScreen from "./components/WelcomeScreen";
import ChatMessage from "./components/ChatMessage";
import ChatInput from "./components/ChatInput";
import { sendQuery } from "./services/chatApi";

export default function App() {
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const activeConversation = useMemo(
    () => conversations.find((item) => item.id === activeId) ?? null,
    [conversations, activeId]
  );

  function createConversation() {
    const conversation = {
      id: crypto.randomUUID(),
      title: "New conversation",
      messages: [],
      createdAt: new Date().toISOString(),
    };
    setConversations((current) => [conversation, ...current]);
    setActiveId(conversation.id);
    setError("");
  }

  function updateConversation(id, updater) {
    setConversations((current) =>
      current.map((conversation) =>
        conversation.id === id ? updater(conversation) : conversation
      )
    );
  }

  async function handleSend(value = input) {
    const query = value.trim();
    if (!query || loading) return;

    const conversationId = activeId ?? crypto.randomUUID();
    const isNew = !activeId;
    const userMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: query,
      createdAt: new Date().toISOString(),
    };

    if (isNew) {
      setActiveId(conversationId);
      setConversations((current) => [
        {
          id: conversationId,
          title: query.length > 30? `${query.slice(0, 30)}…` : query,
          messages: [userMessage],
          createdAt: new Date().toISOString(),
        },
        ...current,
      ]);
    } else {
      updateConversation(conversationId, (conversation) => ({
        ...conversation,
        title:
          conversation.messages.length === 0
            ? query.length > 30
              ? `${query.slice(0, 30)}…`
              : query
            : conversation.title,
        messages: [...conversation.messages, userMessage],
      }));
    }

    setInput("");
    setError("");
    setLoading(true);

    try {
      const result = await sendQuery(query);
      const assistantMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: result.answer,
        cacheHit: Boolean(result.cache_hit),
        tokensSaved: result.tokens_saved ?? 0,
        createdAt: new Date().toISOString(),
      };

      updateConversation(conversationId, (conversation) => ({
        ...conversation,
        messages: [...conversation.messages, assistantMessage],
      }));
    } catch (err) {
      setError(err.message || "Unable to contact the SmartQuery backend.");
    } finally {
      setLoading(false);
    }
  }

  function handleSelectConversation(id) {
    setActiveId(id);
    setError("");
  }

  function handleDeleteConversation(id) {
    setConversations((current) => current.filter((item) => item.id !== id));
    if (activeId === id) setActiveId(null);
  }

  return (
    <div className="app-shell">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onNewChat={createConversation}
        onSelect={handleSelectConversation}
        onDelete={handleDeleteConversation}
      />

      <main className="main-panel">
        <ChatHeader />

        <section className="chat-area">
          {!activeConversation || activeConversation.messages.length === 0 ? (
            <WelcomeScreen onPromptClick={(prompt) => handleSend(prompt)} />
          ) : (
            <div className="message-list">
              {activeConversation.messages.map((message) => (
                <ChatMessage key={message.id} message={message} />
              ))}
              {loading && (
                <div className="assistant-row">
                  <div className="assistant-avatar">S</div>
                  <div className="typing-indicator" aria-label="SmartQuery is thinking">
                    <span />
                    <span />
                    <span />
                  </div>
                </div>
              )}
            </div>
          )}

          {error && (
            <div className="error-banner" role="alert">
              <span>{error}</span>
              <button onClick={() => setError("")} aria-label="Dismiss error">×</button>
            </div>
          )}
        </section>

        <ChatInput
          value={input}
          onChange={setInput}
          onSend={() => handleSend()}
          disabled={loading}
        />
        <p className="disclaimer">
          SmartQuery can make mistakes. Verify important information.
        </p>
      </main>
    </div>
  );
}
