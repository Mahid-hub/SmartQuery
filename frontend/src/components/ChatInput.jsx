import { IoMdSend } from "react-icons/io";

export default function ChatInput({ value, onChange, onSend, disabled }) {
  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      onSend();
    }
  }

  return (
    <div className="composer-wrap">
      <div className="composer">
        <textarea value={value}onChange={(event) => onChange(event.target.value)} onKeyDown={handleKeyDown} placeholder="Message SmartQuery..." rows={1} aria-label="Message SmartQuery" disabled={disabled}/>
        <div className="composer-bottom">
          <div className="composer-hint">
            <span className="sparkle">✦</span>
            <span>Answers may be reused from cache</span>
          </div>
          <button
            className="send-button"
            onClick={onSend}
            disabled={disabled || !value.trim()}
            aria-label="Send message"
          >
            {disabled ? "…" : <IoMdSend />}
          </button>
        </div>
      </div>
    </div>
  );
}
