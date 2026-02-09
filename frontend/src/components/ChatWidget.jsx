'use client';

import React, { useState, useEffect, useRef } from 'react';
import { MessageBox, Input } from 'react-chat-elements';
import 'react-chat-elements/dist/main.css';
import axios from 'axios';

const ChatWidget = () => {
  const [messages, setMessages] = useState([
    {
      position: 'left',
      type: 'text',
      text: 'Hello! I\'m your AI assistant. How can I help you today?',
      date: new Date(),
      title: 'AI Assistant',
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesRef = useRef(null);

  // Debug: Confirm component mounted
  useEffect(() => {
    console.log("ChatWidget component mounted");
  }, []);

  // Scroll to bottom when messages change
  useEffect(() => {
    if (messagesRef.current) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    // Add user message
    const userMessage = {
      position: 'right',
      type: 'text',
      text: inputValue,
      date: new Date(),
      title: 'You',
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Send message to your backend endpoint
      const response = await axios.post('http://localhost:8000/api/chat', {
        message: inputValue
      }, {
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('better_auth_token')}`,
        }
      });

      const aiResponse = {
        position: 'left',
        type: 'text',
        text: response.data.response || 'I received your message.',
        date: new Date(),
        title: 'AI Assistant',
      };

      setMessages(prev => [...prev, aiResponse]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        position: 'left',
        type: 'text',
        text: 'Sorry, there was an error processing your request. Please try again.',
        date: new Date(),
        title: 'AI Assistant',
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div style={{ height: '600px', width: '100%', display: 'flex', flexDirection: 'column', border: '1px solid #ddd', borderRadius: '8px', overflow: 'hidden' }}>
      <div
        ref={messagesRef}
        style={{
          flex: 1,
          padding: '10px',
          overflowY: 'auto',
          backgroundColor: '#f9f9f9',
          display: 'flex',
          flexDirection: 'column',
          gap: '10px'
        }}
      >
        {messages.map((msg, index) => (
          <MessageBox
            key={index}
            position={msg.position}
            type={msg.type}
            text={msg.text}
            date={msg.date}
            title={msg.title}
            dateStringOptions={{ hour: '2-digit', minute: '2-digit' }}
          />
        ))}
        {isLoading && (
          <div style={{ display: 'flex', justifyContent: 'flex-start', padding: '5px' }}>
            <div style={{
              backgroundColor: '#e9ecef',
              padding: '10px 15px',
              borderRadius: '18px',
              fontSize: '12px',
              color: '#6c757d'
            }}>
              AI is thinking...
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSendMessage} style={{ padding: '10px', borderTop: '1px solid #ddd' }}>
        <Input
          placeholder="Type your message here..."
          value={inputValue}
          multiline={false}
          onKeyPress={(event) => {
            if (event.key === 'Enter' && !event.shiftKey) {
              event.preventDefault();
              handleSendMessage(event);
            }
          }}
          onChange={(event) => setInputValue(event.target.value)}
          rightButtons={
            <button
              type="submit"
              disabled={!inputValue.trim() || isLoading}
              style={{
                padding: '8px 16px',
                backgroundColor: inputValue.trim() && !isLoading ? '#007bff' : '#ccc',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: inputValue.trim() && !isLoading ? 'pointer' : 'not-allowed'
              }}
            >
              Send
            </button>
          }
        />
      </form>
    </div>
  );
};

export default ChatWidget;