export default function WelcomeScreen({ onPromptClick }) {
  return (
    <div className="welcome-screen">
      <p className="eyebrow">YOUR KNOWLEDGE, REIMAGINED</p>
      <h2>What can I help you<br /><span>figure out today?</span></h2>
      <p className="welcome-description">
        Ask anything. SmartQuery looks for useful answers already available
        before generating a new response.
      </p>

      <div className="quick-prompts">
        <span>TRY ASKING</span>
        {[
          "What is artificial intelligence?",
          "Explain semantic search in simple words",
          "What is RAG?",
        ].map((prompt) => (
          <button key={prompt} onClick={() => onPromptClick(prompt)}>{prompt}</button>
        ))}
      </div>
    </div>
  );
}
