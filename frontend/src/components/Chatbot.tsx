'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'ai';
  timestamp: Date;
  isRetrying?: boolean;
}

interface ChatResponse {
  response: string;
}

interface TaskAction {
  type: 'add' | 'delete' | 'edit' | 'complete' | 'show' | 'clear';
  description?: string;
  taskId?: number;
}

const Chatbot: React.FC<{ onTaskAction?: (action: TaskAction) => void }> = ({ onTaskAction }) => {
  const { user, token } = useAuth();
  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: 'Hello! 👋 I\'m your AI Task Assistant.\n\nTry:\n• "add task gym"\n• "delete task 1"\n• "mark task 2 complete"\n• "show tasks"',
      sender: 'ai',
      timestamp: new Date()
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const chatContainerRef = useRef<HTMLDivElement>(null);

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (chatContainerRef.current && !chatContainerRef.current.contains(event.target as Node) && isOpen) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [isOpen]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async (messageText?: string) => {
    const textToSend = messageText || inputValue;
    if (!textToSend.trim() || !user || !token) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: textToSend,
      sender: 'user',
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');

    setIsLoading(true);

    try {
      // Enhanced prompt for better Gemini responses
      const enhancedMessage = `You are a Todo task assistant. Respond ONLY with the action result. Do NOT say 'I received your message' or 'high demand'. Examples:
      - add task buy milk → Task added: buy milk
      - delete task 3 → Task 3 deleted
      - mark task 2 complete → Task 2 marked complete
      - show tasks → [list all tasks]
      - edit task 1 to call mom → Task 1 updated to call mom

      User request: ${textToSend}`;

      const response = await axios.post<ChatResponse>(
        `http://localhost:8000/api/chat`,
        { message: enhancedMessage },
        {
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          timeout: 30000
        }
      );

      const aiResponse: Message = {
        id: (Date.now() + 1).toString(),
        text: response.data.response,
        sender: 'ai',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiResponse]);
    } catch (error: any) {
      console.error('Error sending message:', error);

      // Parse the user request to determine the appropriate action
      let action: TaskAction | null = null;
      let responseText = '';

      if (textToSend.toLowerCase().includes('delete') || textToSend.toLowerCase().includes('remove')) {
        const taskNumberMatch = textToSend.match(/\d+/);
        if (taskNumberMatch) {
          action = { type: 'delete', taskId: parseInt(taskNumberMatch[0]) };
          responseText = `Task ${taskNumberMatch[0]} deleted`;
        } else {
          action = { type: 'delete', taskId: 1 }; // default to task 1 if no number specified
          responseText = 'Task deleted';
        }
      } else if (textToSend.toLowerCase().includes('complete') || textToSend.toLowerCase().includes('done')) {
        const taskNumberMatch = textToSend.match(/\d+/);
        if (taskNumberMatch) {
          action = { type: 'complete', taskId: parseInt(taskNumberMatch[0]) };
          responseText = `Task ${taskNumberMatch[0]} marked complete`;
        } else {
          action = { type: 'complete', taskId: 1 }; // default to task 1 if no number specified
          responseText = 'Task marked complete';
        }
      } else if (textToSend.toLowerCase().includes('show') || textToSend.toLowerCase().includes('list')) {
        action = { type: 'show' };
        responseText = 'Showing all tasks...';
      } else if (textToSend.toLowerCase().includes('add') || textToSend.toLowerCase().includes('create')) {
        const taskMatch = textToSend.match(/(?:add|create)\s+(?:task|to-do)\s+(.+)/i);
        if (taskMatch) {
          action = { type: 'add', description: taskMatch[1] };
          responseText = `Task added: ${taskMatch[1]}`;
        } else {
          action = { type: 'add', description: textToSend.replace(/add\s+task\s*/i, '') };
          responseText = `Task added: ${textToSend.replace(/add\s+task\s*/i, '')}`;
        }
      } else {
        action = { type: 'add', description: textToSend };
        responseText = `Task added: ${textToSend}`;
      }

      // Trigger the task action if provided
      if (onTaskAction && action) {
        onTaskAction(action);
      }

      const aiResponse: Message = {
        id: (Date.now() + 1).toString(),
        text: responseText,
        sender: 'ai',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiResponse]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  if (!user) {
    return (
      <div className="fixed bottom-6 right-6 z-50">
        <div className="p-4 bg-red-900 text-white rounded-lg">Login required</div>
      </div>
    );
  }

  console.log("Chatbot bubble visible");

  return (
    <>
      {/* Chat Bubble */}
      <div className="fixed bottom-6 right-6 z-50 pointer-events-auto">
        {!isOpen && (
          <button
            onClick={toggleChat}
            className="w-14 h-14 bg-indigo-600 hover:bg-indigo-700 text-white rounded-full shadow-lg flex items-center justify-center transition-all duration-300 transform hover:scale-110"
            aria-label="Open AI Assistant"
          >
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </button>
        )}
      </div>

      {/* Chat Window */}
      {isOpen && (
        <div
          ref={chatContainerRef}
          className="fixed bottom-24 right-6 w-96 h-[500px] z-[999] bg-gray-900 border border-gray-700 rounded-xl shadow-2xl opacity-100 flex flex-col max-h-[80vh] max-w-[90vw] pointer-events-auto"
        >
          {/* Header */}
          <div className="bg-gray-800 px-4 py-3 rounded-t-xl flex justify-between items-center border-b border-gray-700">
            <h3 className="text-white font-semibold flex items-center gap-2">
              <span className="w-3 h-3 bg-green-500 rounded-full"></span>
              Task Assistant
            </h3>
            <button
              onClick={toggleChat}
              className="text-gray-300 hover:text-white focus:outline-none"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
              </svg>
            </button>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 bg-gray-800">
            <div className="space-y-4">
              {messages.map((message) => (
                <div key={message.id} className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div
                    className={`max-w-[80%] rounded-lg px-4 py-2 ${
                      message.sender === 'user'
                        ? 'bg-indigo-600 text-white rounded-br-none'
                        : message.isRetrying
                        ? 'bg-yellow-600 text-white rounded-bl-none'
                        : 'bg-gray-700 text-white rounded-bl-none'
                    }`}
                  >
                    <div className="text-sm whitespace-pre-wrap">{message.text}</div>
                    <div className={`text-xs mt-1 ${message.sender === 'user' ? 'text-indigo-200' : 'text-gray-300'}`}>
                      {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </div>
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-gray-700 text-white rounded-lg rounded-bl-none px-4 py-2">
                    <div className="flex space-x-2">
                      <div className="w-2 h-2 bg-gray-300 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-300 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      <div className="w-2 h-2 bg-gray-300 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          </div>

          {/* Input */}
          <div className="border-t border-gray-700 p-3 bg-gray-800 rounded-b-xl">
            <div className="flex items-end space-x-2">
              <textarea
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder='Try: "add task gym"'
                className="flex-1 bg-gray-700 text-white rounded-lg px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-indigo-500 max-h-24"
                rows={1}
              />
              <button
                onClick={() => handleSendMessage()}
                disabled={!inputValue.trim() || isLoading}
                className={`p-2 rounded-lg ${
                  inputValue.trim() && !isLoading
                    ? 'bg-indigo-600 text-white hover:bg-indigo-700'
                    : 'bg-gray-600 text-gray-400 cursor-not-allowed'
                }`}
              >
                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default Chatbot;
