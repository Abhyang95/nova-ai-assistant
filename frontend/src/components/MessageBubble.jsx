function MessageBubble({ message }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-3xl rounded-2xl px-6 py-4 ${
          isUser
            ? "bg-indigo-600"
            : "bg-slate-800 border border-slate-700"
        }`}
      >
        {message.text}
      </div>
    </div>
  );
}

export default MessageBubble;