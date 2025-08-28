import React, { useState, useEffect } from 'react';
import './App.css';  // Assuming you have updated CSS

const Chatbot = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isFirstMessage, setIsFirstMessage] = useState(true);  // To track if it's the first input

  // Opening message when the chat starts
  useEffect(() => {
    const openingMessage = { sender: 'bot', text: "Welcome! How can I help you with chemical-related data today?" };
    setMessages([openingMessage]);
  }, []);

  // Handle sending messages
  const handleSend = async () => {
    if (!input.trim()) return;

    // Append user's message to the chat
    const userMessage = { sender: 'user', text: input };
    setMessages(prevMessages => [...prevMessages, userMessage]);

    try {
      // Determine which endpoint to call: /receive for first message, /continue for subsequent ones
      let endpoint = isFirstMessage ? '/receive' : '/continue';

      // Send the appropriate request to the backend
      const response = await fetch(`http://127.0.0.1:8000${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(
          isFirstMessage ? { data: { additionalProp1: input } } : { text: input }
        ),
      });

      const data = await response.json();

      // For the first message, the backend sends both the bot's response and a chemical list
      const botMessage = { 
        sender: 'bot', 
        text: data.values || data.response,
        chemicals: data.list || []  // Add the list of chemicals if present
      };
      setMessages(prevMessages => [...prevMessages, botMessage]);

      // After the first message, switch to using /continue
      setIsFirstMessage(false);

    } catch (error) {
      console.error("Error sending message:", error);
      const errorMessage = { sender: 'bot', text: "Sorry, something went wrong!" };
      setMessages(prevMessages => [...prevMessages, errorMessage]);
    }

    // Clear input field after sending
    setInput('');
  };

  return (
    <div className="chatbot-container">
      <div className="chat-header">
        <h2>SubChem</h2>
      </div>
      
      <div className="chat-box">
        {messages.map((msg, index) => (
          <div
            key={index}
            className={`chat-message ${msg.sender === 'user' ? 'user-message' : 'bot-message'}`}
          >
            {msg.text}

            {/* Display chemicals if available */}
            {msg.chemicals && msg.chemicals.length > 0 && (
              <div className="chemicals-list">
                <strong>Chemicals Detected:</strong>
                <ul>
                  {msg.chemicals.split(', ').map((chemical, idx) => (
                    <li key={idx}>{chemical}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="chat-input">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
        />
        <button onClick={handleSend}>Send</button>
      </div>
    </div>
  );
};

export default Chatbot;
