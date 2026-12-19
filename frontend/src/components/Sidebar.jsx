function Icon({ children }) {
  return <span className="icon" aria-hidden="true">{children}</span>;
}

export default function Sidebar({conversations, activeId, onNewChat, onSelect, onDelete,}) {
  return (
    <aside className="sidebar">
      <div className="sidebar-top">
        <div className="brand">
          <div className="brand-mark">S</div>
          <span>SmartQuery</span>
        </div>
        <button className="icon-button mobile-new" onClick={onNewChat} aria-label="New chat">
          <Icon>＋</Icon>
        </button>
      </div>

      <button className="new-chat-button" onClick={onNewChat}>
        <Icon>＋</Icon>
        <span>New chat</span>
        <kbd>Ctrl K</kbd>
      </button>

      <div className="sidebar-section">
        <p className="section-label">YOUR CHATS</p>
        {conversations.length === 0 ? (
          <p className="empty-history">Your conversations will appear here.</p>
        ) : (
          <div className="history-list">
            {conversations.map((conversation) => (
              <div
                key={conversation.id}
                className={`history-item ${activeId === conversation.id ? "active" : ""}`}
              >
                <button
                  className="history-title"
                  onClick={() => onSelect(conversation.id)}
                  title={conversation.title}
                >
                  <Icon>◷</Icon>
                  <span>{conversation.title}</span>
                </button>
                <button
                  className="delete-chat"
                  onClick={() => onDelete(conversation.id)}
                  aria-label={`Delete ${conversation.title}`}
                  title="Delete conversation"
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="sidebar-bottom">
        <div className="profile-row">
          <div className="profile-avatar">M</div>
          <div className="profile-copy">
            <strong>Workspace</strong>
            <span>Organizations account</span>
          </div>
          <span className="profile-menu">•••</span>
        </div>
      </div>
    </aside>
  );
}
