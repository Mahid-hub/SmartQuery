export default function ChatHeader() {
  return (
    <header className="chat-header">
      <div className="header-title">
        <span className="mobile-brand-mark">S</span>
        <div>
          <h1>AI Assistant</h1>
          <p><span className="status-dot" /> SmartQuery engine</p>
        </div>
      </div>
      <div className="header-actions">
        {/* <div className="mode-pill"><span>✦</span> Cache enabled</div> */}
        <button className="header-icon-button" title="More options" aria-label="More options">
          •••
        </button>
      </div>
    </header>
  );
}
