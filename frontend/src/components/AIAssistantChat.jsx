import React, { useState, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { addMessage, setLoading, setInteractionId } from '../store/chatSlice';
import { syncFromAgent } from '../store/interactionFormSlice';
import { Send, Bot, User, CheckCircle, Sparkles, AlertTriangle } from 'lucide-react';
import axios from 'axios';

const AIAssistantChat = () => {
  const dispatch = useDispatch();
  const { messages, isLoading, interactionId } = useSelector(state => state.chat);
  const [input, setInput] = useState('');
  const endOfMessagesRef = useRef(null);

  const scrollToBottom = () => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userText = input.trim();
    setInput('');
    dispatch(addMessage({ role: 'user', content: userText }));
    dispatch(setLoading(true));

    try {
      const res = await axios.post('http://localhost:8000/chat', {
        message: userText,
        interaction_id: interactionId
      });

      const data = res?.data || {};
      const msgType = data.message_type || 'success';
      
      // Dispatch agent text response
      if (data.reply) {
        dispatch(addMessage({ role: 'assistant', content: data.reply }));
      }
      
      // Sync form if we got structured data back
      if (data.sync_data) {
        try {
          dispatch(syncFromAgent(data.sync_data));
          if (data.sync_data.id) {
            dispatch(setInteractionId(data.sync_data.id));
          }
        } catch (syncErr) {
          console.error("Error syncing structured data:", syncErr);
        }
        
        // Show confirmation card if it's a creation/update
        dispatch(addMessage({ 
          role: 'system_card', 
          type: msgType,
          content: msgType === 'warning' 
            ? 'Warning: The interaction was logged, but the compliance check was flagged. See the chat for details.' 
            : 'Interaction logged successfully! The details (HCP Name, Date, Sentiment, Materials) have been automatically populated based on your summary. Would you like me to suggest a follow-up action?' 
        }));
      }

    } catch (err) {
      console.error("Chat request failed:", err);
      dispatch(addMessage({ role: 'assistant', content: "Sorry, something went wrong displaying the response." }));
    } finally {
      dispatch(setLoading(false));
    }
  };

  return (
    <div className="flex flex-col h-full bg-gray-50 border-l border-gray-200">
      
      {/* Header */}
      <div className="p-5 bg-white border-b border-gray-200 flex items-center gap-3">
        <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center">
          <Sparkles size={16} />
        </div>
        <div>
          <h2 className="font-semibold text-gray-800">AI Assistant</h2>
          <p className="text-xs text-gray-500">Log interaction details here via chat</p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            
            {msg.role === 'assistant' && (
              <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center flex-shrink-0 mt-1">
                <Bot size={16} />
              </div>
            )}
            
            <div className={`max-w-[80%] rounded-2xl p-4 text-sm whitespace-pre-wrap ${
              msg.role === 'user' 
                ? 'bg-gray-800 text-white rounded-br-none'
                : msg.role === 'system_card'
                ? (msg.type === 'warning' ? 'bg-amber-50 border border-amber-200 text-amber-800 w-full rounded-xl' : 'bg-green-50 border border-green-200 text-green-800 w-full rounded-xl')
                : 'bg-white border border-gray-200 text-gray-700 rounded-bl-none shadow-sm'
            }`}>
              {msg.role === 'system_card' ? (
                <div className="flex gap-2 items-start">
                   {msg.type === 'warning' ? (
                     <AlertTriangle className="text-amber-500 mt-0.5 flex-shrink-0" size={16} />
                   ) : (
                     <CheckCircle className="text-green-500 mt-0.5 flex-shrink-0" size={16} />
                   )}
                   <p className="font-medium">{msg.content}</p>
                </div>
              ) : (
                <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
              )}
            </div>

            {msg.role === 'user' && (
              <div className="w-8 h-8 rounded-full bg-gray-200 text-gray-600 flex items-center justify-center flex-shrink-0 mt-1">
                <User size={16} />
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="flex gap-3 justify-start">
            <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center flex-shrink-0 mt-1">
              <Bot size={16} />
            </div>
            <div className="bg-white border border-gray-200 rounded-2xl rounded-bl-none p-4 shadow-sm flex gap-1 items-center">
              <div className="w-2 h-2 bg-gray-300 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-gray-300 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
              <div className="w-2 h-2 bg-gray-300 rounded-full animate-bounce" style={{animationDelay: '0.4s'}}></div>
            </div>
          </div>
        )}
        <div ref={endOfMessagesRef} />
      </div>

      {/* Input */}
      <div className="p-4 bg-white border-t border-gray-200">
        <div className="flex items-center gap-2 bg-gray-50 border border-gray-300 rounded-full p-1 pl-4 focus-within:ring-2 focus-within:ring-blue-500 focus-within:bg-white transition-all">
          <input 
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
            placeholder="Type interaction summary..."
            className="flex-1 bg-transparent border-none outline-none text-sm py-2"
          />
          <button 
            onClick={handleSend}
            disabled={isLoading || !input.trim()}
            className="p-2 bg-blue-600 text-white rounded-full hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
          >
            <Send size={16} />
          </button>
        </div>
        <p className="text-center text-xs text-gray-400 mt-3 font-medium">Powered by LangGraph & Groq</p>
      </div>

    </div>
  );
};

export default AIAssistantChat;
