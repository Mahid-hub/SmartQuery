function AssistantMark() {
  return <div className="assistant-avatar">S</div>;
}

export default function ChatMessage({ message }) {
  const isUser = message.role === "user";

  async function copyMessage() {
    try {
      await navigator.clipboard.writeText(message.content);
    } catch {
      // Clipboard access may be unavailable on non-secure origins.
    }
  }

  return (
    <article className={`message-row ${isUser ? "user-row" : "assistant-row"}`}>
      {!isUser && <AssistantMark />}
      <div className="message-content-wrap">
        <div className="message-author">{isUser ? "You" : "SmartQuery"}</div>
        <div className={`message-bubble ${isUser ? "user-bubble" : "assistant-bubble"}`}>
          {message.content}
        </div>
        {!isUser && (
          <div className="message-meta">
            {message.cacheHit ? (
              <span className="cache-hit-label">✦ Reused from cache</span>
            ) : (
              <span className="generated-label">✧ Generated response</span>
            )}
            {message.tokensSaved > 0 && (
              <span>{message.tokensSaved} tokens saved</span>
            )}
            <button onClick={copyMessage} className="copy-button">Copy</button>
          </div>
        )}
      </div>
    </article>
  );
}
