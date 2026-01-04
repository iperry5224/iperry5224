import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Users, Search, MessageCircle, Send, X, UserPlus, Check, XCircle, Eye, EyeOff, Bell, Circle } from 'lucide-react';
import { toast } from 'sonner';
import { useAuth } from '../context/AuthContext';

const ColleaguesChat = () => {
  const { user, token } = useAuth();
  const [colleagues, setColleagues] = useState([]);
  const [pendingRequests, setPendingRequests] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [showSearch, setShowSearch] = useState(false);
  const [selectedColleague, setSelectedColleague] = useState(null);
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [isInvisible, setIsInvisible] = useState(false);
  const [typingUsers, setTypingUsers] = useState({});
  const [showRequests, setShowRequests] = useState(false);
  const [ws, setWs] = useState(null);
  const [sendingMessage, setSendingMessage] = useState(false);
  const messagesEndRef = useRef(null);
  const typingTimeoutRef = useRef(null);
  const wsRef = useRef(null);
  const [isTyping, setIsTyping] = useState(false);

  const API_URL = process.env.REACT_APP_BACKEND_URL;
  const WS_URL = API_URL.replace('https://', 'wss://').replace('http://', 'ws://');

  // Fetch colleagues
  const fetchColleagues = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/colleagues`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setColleagues(data.colleagues || []);
      }
    } catch (error) {
      console.error('Error fetching colleagues:', error);
    }
  }, [API_URL, token]);

  // Fetch pending requests
  const fetchRequests = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/colleagues/requests`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setPendingRequests(data.requests || []);
      }
    } catch (error) {
      console.error('Error fetching requests:', error);
    }
  }, [API_URL, token]);

  // Fetch visibility status
  const fetchVisibility = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/user/visibility`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setIsInvisible(data.is_invisible || false);
      }
    } catch (error) {
      console.error('Error fetching visibility:', error);
    }
  }, [API_URL, token]);

  // Connect WebSocket
  useEffect(() => {
    if (!token) return;

    const connectWs = () => {
      const websocket = new WebSocket(`${WS_URL}/ws/chat/${token}`);
      
      websocket.onopen = () => {
        console.log('WebSocket connected');
        wsRef.current = websocket;
        setWs(websocket);
      };

      websocket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        switch (data.type) {
          case 'new_message':
            if (selectedColleague && data.message.from_user_id === selectedColleague.id) {
              setMessages(prev => [...prev, data.message]);
            }
            // Update unread count for colleague
            setColleagues(prev => prev.map(c => 
              c.id === data.message.from_user_id 
                ? { ...c, unread_count: (c.unread_count || 0) + 1 }
                : c
            ));
            toast.info(`New message from ${data.message.from_username}`);
            break;
          
          case 'typing':
            setTypingUsers(prev => ({
              ...prev,
              [data.from_user_id]: data.is_typing
            }));
            break;
          
          case 'messages_read':
            setMessages(prev => prev.map(m => 
              m.to_user_id === data.by_user_id ? { ...m, read: true } : m
            ));
            break;
          
          case 'status_update':
            setColleagues(prev => prev.map(c => 
              c.id === data.user_id ? { ...c, online: data.online } : c
            ));
            break;
          
          case 'colleague_request':
            setPendingRequests(prev => [...prev, data.request]);
            toast.info(`New colleague request from ${data.request.from_username}`);
            break;
          
          case 'request_accepted':
            fetchColleagues();
            toast.success(`${data.colleague.name} accepted your request!`);
            break;
          
          default:
            break;
        }
      };

      websocket.onclose = () => {
        console.log('WebSocket disconnected');
        wsRef.current = null;
        setWs(null);
        // Reconnect after 5 seconds
        setTimeout(connectWs, 5000);
      };

      websocket.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
    };

    connectWs();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [token, WS_URL, selectedColleague, fetchColleagues]);

  // Initial data fetch
  useEffect(() => {
    if (token) {
      fetchColleagues();
      fetchRequests();
      fetchVisibility();
    }
  }, [token, fetchColleagues, fetchRequests, fetchVisibility]);

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Search users
  const searchUsers = async () => {
    if (!searchQuery.trim()) return;
    
    setIsSearching(true);
    try {
      const response = await fetch(`${API_URL}/api/users/search?username=${encodeURIComponent(searchQuery)}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setSearchResults(data.users || []);
      }
    } catch (error) {
      console.error('Error searching users:', error);
      toast.error('Search failed');
    } finally {
      setIsSearching(false);
    }
  };

  // Send colleague request
  const sendRequest = async (username) => {
    try {
      const response = await fetch(`${API_URL}/api/colleagues/request`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ to_username: username })
      });
      
      if (response.ok) {
        toast.success('Request sent!');
        setSearchResults(prev => prev.map(u => 
          u.name === username ? { ...u, request_pending: true, request_sent_by_me: true } : u
        ));
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to send request');
      }
    } catch (error) {
      console.error('Error sending request:', error);
      toast.error('Failed to send request');
    }
  };

  // Respond to request
  const respondToRequest = async (requestId, action) => {
    try {
      const response = await fetch(`${API_URL}/api/colleagues/respond`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ request_id: requestId, action })
      });
      
      if (response.ok) {
        toast.success(`Request ${action}ed`);
        setPendingRequests(prev => prev.filter(r => r.id !== requestId));
        if (action === 'accept') {
          fetchColleagues();
        }
      }
    } catch (error) {
      console.error('Error responding to request:', error);
      toast.error('Failed to respond');
    }
  };

  // Fetch messages for selected colleague
  const fetchMessages = async (colleagueId) => {
    try {
      const response = await fetch(`${API_URL}/api/messages/${colleagueId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setMessages(data.messages || []);
        // Clear unread count
        setColleagues(prev => prev.map(c => 
          c.id === colleagueId ? { ...c, unread_count: 0 } : c
        ));
      }
    } catch (error) {
      console.error('Error fetching messages:', error);
    }
  };

  // Select colleague to chat
  const selectColleague = (colleague) => {
    setSelectedColleague(colleague);
    fetchMessages(colleague.id);
    setShowSearch(false);
    setShowRequests(false);
  };

  // Send message
  const sendMessage = async () => {
    if (!newMessage.trim() || !selectedColleague || sendingMessage) return;
    
    setSendingMessage(true);
    try {
      const response = await fetch(`${API_URL}/api/messages`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          to_user_id: selectedColleague.id,
          content: newMessage
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        setMessages(prev => [...prev, {
          id: data.id,
          from_user_id: user.id,
          from_username: user.name,
          to_user_id: selectedColleague.id,
          content: newMessage,
          read: false,
          created_at: data.created_at
        }]);
        setNewMessage('');
      }
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to send message');
    } finally {
      setSendingMessage(false);
    }
  };

  // Handle typing indicator
  const handleTyping = () => {
    if (!selectedColleague || !ws) return;
    
    if (!isTyping) {
      setIsTyping(true);
      ws.send(JSON.stringify({
        type: 'typing',
        to_user_id: selectedColleague.id,
        is_typing: true
      }));
    }
    
    clearTimeout(typingTimeoutRef.current);
    typingTimeoutRef.current = setTimeout(() => {
      setIsTyping(false);
      ws.send(JSON.stringify({
        type: 'typing',
        to_user_id: selectedColleague.id,
        is_typing: false
      }));
    }, 2000);
  };

  // Toggle visibility
  const toggleVisibility = async () => {
    try {
      const response = await fetch(`${API_URL}/api/user/visibility`, {
        method: 'PUT',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ is_invisible: !isInvisible })
      });
      
      if (response.ok) {
        setIsInvisible(!isInvisible);
        toast.success(isInvisible ? 'You are now visible' : 'You are now invisible');
      }
    } catch (error) {
      console.error('Error toggling visibility:', error);
      toast.error('Failed to update visibility');
    }
  };

  // Format time
  const formatTime = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) return 'now';
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    return date.toLocaleDateString();
  };

  if (!user) {
    return null;
  }

  return (
    <div className="bg-white border-2 border-blue-200 shadow-[0_0_15px_rgba(37,99,235,0.15)]" data-testid="colleagues-chat-section">
      {/* Header */}
      <div className="border-b border-blue-100 p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Users className="w-5 h-5 text-blue-900" />
            <h2 className="text-lg font-black font-primary uppercase tracking-tight text-blue-900">Colleagues</h2>
            {pendingRequests.length > 0 && (
              <span className="bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full">
                {pendingRequests.length}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={toggleVisibility}
              className={`p-1.5 rounded transition-colors ${isInvisible ? 'bg-slate-200 text-slate-600' : 'bg-green-100 text-green-600'}`}
              title={isInvisible ? 'You are invisible' : 'You are visible'}
            >
              {isInvisible ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
            <button
              onClick={() => { setShowRequests(!showRequests); setShowSearch(false); setSelectedColleague(null); }}
              className={`p-1.5 rounded transition-colors relative ${showRequests ? 'bg-blue-100 text-blue-600' : 'hover:bg-slate-100'}`}
            >
              <Bell className="w-4 h-4" />
              {pendingRequests.length > 0 && (
                <span className="absolute -top-1 -right-1 bg-red-500 w-2 h-2 rounded-full"></span>
              )}
            </button>
            <button
              onClick={() => { setShowSearch(!showSearch); setShowRequests(false); setSelectedColleague(null); }}
              className={`p-1.5 rounded transition-colors ${showSearch ? 'bg-blue-100 text-blue-600' : 'hover:bg-slate-100'}`}
            >
              <UserPlus className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      <div className="flex" style={{ height: '300px' }}>
        {/* Colleagues List */}
        <div className="w-1/3 border-r border-slate-200 overflow-y-auto">
          {colleagues.length === 0 ? (
            <div className="p-4 text-center text-slate-500 text-sm">
              <p>No colleagues yet</p>
              <button
                onClick={() => setShowSearch(true)}
                className="text-blue-600 hover:underline mt-1"
              >
                Find colleagues
              </button>
            </div>
          ) : (
            colleagues.map((colleague) => (
              <button
                key={colleague.id}
                onClick={() => selectColleague(colleague)}
                className={`w-full p-3 text-left border-b border-slate-100 hover:bg-slate-50 transition-colors ${
                  selectedColleague?.id === colleague.id ? 'bg-blue-50' : ''
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="relative">
                      <div className="w-8 h-8 rounded-full bg-blue-900 text-white flex items-center justify-center text-xs font-bold">
                        {colleague.name?.charAt(0).toUpperCase()}
                      </div>
                      <Circle
                        className={`w-2.5 h-2.5 absolute -bottom-0.5 -right-0.5 ${
                          colleague.online ? 'fill-green-500 text-green-500' : 'fill-slate-300 text-slate-300'
                        }`}
                      />
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-slate-900 truncate max-w-[100px]">{colleague.name}</p>
                      <p className="text-xs text-slate-500">
                        {colleague.online ? 'Online' : `Last seen ${formatTime(colleague.last_seen)}`}
                      </p>
                    </div>
                  </div>
                  {colleague.unread_count > 0 && (
                    <span className="bg-blue-600 text-white text-xs font-bold px-1.5 py-0.5 rounded-full">
                      {colleague.unread_count}
                    </span>
                  )}
                </div>
              </button>
            ))
          )}
        </div>

        {/* Main Content Area */}
        <div className="flex-1 flex flex-col">
          {/* Search Users View */}
          {showSearch && (
            <div className="p-3 flex-1 overflow-y-auto">
              <div className="flex gap-2 mb-3">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && searchUsers()}
                  placeholder="Search by username..."
                  className="flex-1 px-3 py-1.5 text-sm border border-slate-200 rounded focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
                />
                <button
                  onClick={searchUsers}
                  disabled={isSearching}
                  className="px-3 py-1.5 bg-blue-900 text-white rounded hover:bg-blue-800 disabled:opacity-50"
                >
                  <Search className="w-4 h-4" />
                </button>
              </div>
              
              {searchResults.length > 0 ? (
                <div className="space-y-2">
                  {searchResults.map((result) => (
                    <div key={result.id} className="flex items-center justify-between p-2 bg-slate-50 rounded">
                      <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-full bg-blue-900 text-white flex items-center justify-center text-xs font-bold">
                          {result.name?.charAt(0).toUpperCase()}
                        </div>
                        <span className="text-sm font-medium">{result.name}</span>
                      </div>
                      {result.is_colleague ? (
                        <span className="text-xs text-green-600 font-medium">Colleague</span>
                      ) : result.request_pending ? (
                        <span className="text-xs text-amber-600 font-medium">
                          {result.request_sent_by_me ? 'Request Sent' : 'Pending'}
                        </span>
                      ) : (
                        <button
                          onClick={() => sendRequest(result.name)}
                          className="px-2 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700"
                        >
                          Add
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              ) : searchQuery && !isSearching ? (
                <p className="text-center text-slate-500 text-sm">No users found</p>
              ) : null}
            </div>
          )}

          {/* Pending Requests View */}
          {showRequests && (
            <div className="p-3 flex-1 overflow-y-auto">
              <h3 className="text-sm font-bold text-slate-700 mb-2">Pending Requests</h3>
              {pendingRequests.length === 0 ? (
                <p className="text-center text-slate-500 text-sm">No pending requests</p>
              ) : (
                <div className="space-y-2">
                  {pendingRequests.map((request) => (
                    <div key={request.id} className="flex items-center justify-between p-2 bg-slate-50 rounded">
                      <div className="flex items-center gap-2">
                        <div className="w-8 h-8 rounded-full bg-blue-900 text-white flex items-center justify-center text-xs font-bold">
                          {request.from_username?.charAt(0).toUpperCase()}
                        </div>
                        <div>
                          <p className="text-sm font-medium">{request.from_username}</p>
                          <p className="text-xs text-slate-500">{formatTime(request.created_at)}</p>
                        </div>
                      </div>
                      <div className="flex gap-1">
                        <button
                          onClick={() => respondToRequest(request.id, 'accept')}
                          className="p-1.5 bg-green-100 text-green-600 rounded hover:bg-green-200"
                        >
                          <Check className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => respondToRequest(request.id, 'decline')}
                          className="p-1.5 bg-red-100 text-red-600 rounded hover:bg-red-200"
                        >
                          <XCircle className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Chat View */}
          {selectedColleague && !showSearch && !showRequests && (
            <>
              {/* Chat Header */}
              <div className="p-2 border-b border-slate-200 flex items-center justify-between bg-slate-50">
                <div className="flex items-center gap-2">
                  <div className="relative">
                    <div className="w-8 h-8 rounded-full bg-blue-900 text-white flex items-center justify-center text-xs font-bold">
                      {selectedColleague.name?.charAt(0).toUpperCase()}
                    </div>
                    <Circle
                      className={`w-2.5 h-2.5 absolute -bottom-0.5 -right-0.5 ${
                        selectedColleague.online ? 'fill-green-500 text-green-500' : 'fill-slate-300 text-slate-300'
                      }`}
                    />
                  </div>
                  <div>
                    <p className="text-sm font-semibold">{selectedColleague.name}</p>
                    <p className="text-xs text-slate-500">
                      {typingUsers[selectedColleague.id] ? (
                        <span className="text-blue-600">typing...</span>
                      ) : selectedColleague.online ? (
                        'Online'
                      ) : (
                        `Last seen ${formatTime(selectedColleague.last_seen)}`
                      )}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => setSelectedColleague(null)}
                  className="p-1 hover:bg-slate-200 rounded"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-3 space-y-2">
                {messages.length === 0 ? (
                  <p className="text-center text-slate-500 text-sm py-8">
                    No messages yet. Say hello!
                  </p>
                ) : (
                  messages.map((message) => (
                    <div
                      key={message.id}
                      className={`flex ${message.from_user_id === user.id ? 'justify-end' : 'justify-start'}`}
                    >
                      <div
                        className={`max-w-[70%] px-3 py-1.5 rounded-lg ${
                          message.from_user_id === user.id
                            ? 'bg-blue-600 text-white'
                            : 'bg-slate-100 text-slate-900'
                        }`}
                      >
                        <p className="text-sm break-words">{message.content}</p>
                        <div className={`flex items-center gap-1 mt-0.5 ${
                          message.from_user_id === user.id ? 'justify-end' : ''
                        }`}>
                          <span className={`text-xs ${
                            message.from_user_id === user.id ? 'text-blue-200' : 'text-slate-400'
                          }`}>
                            {formatTime(message.created_at)}
                          </span>
                          {message.from_user_id === user.id && (
                            <span className={`text-xs ${message.read ? 'text-blue-200' : 'text-blue-300'}`}>
                              {message.read ? '✓✓' : '✓'}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                  ))
                )}
                <div ref={messagesEndRef} />
              </div>

              {/* Message Input */}
              <div className="p-2 border-t border-slate-200">
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={newMessage}
                    onChange={(e) => {
                      setNewMessage(e.target.value);
                      handleTyping();
                    }}
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                    placeholder="Type a message..."
                    className="flex-1 px-3 py-1.5 text-sm border border-slate-200 rounded focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
                  />
                  <button
                    onClick={sendMessage}
                    disabled={!newMessage.trim() || sendingMessage}
                    className="px-3 py-1.5 bg-blue-900 text-white rounded hover:bg-blue-800 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <Send className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </>
          )}

          {/* Empty State */}
          {!selectedColleague && !showSearch && !showRequests && (
            <div className="flex-1 flex items-center justify-center text-slate-500">
              <div className="text-center">
                <MessageCircle className="w-10 h-10 mx-auto mb-2 opacity-50" />
                <p className="text-sm">Select a colleague to start chatting</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ColleaguesChat;
