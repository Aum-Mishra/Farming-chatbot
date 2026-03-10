import { MessageSquare, Plus, MoreVertical, Sparkles, Shield, Trash2 } from 'lucide-react';
import { motion } from 'motion/react';
import { useState } from 'react';
import { WeatherWidget } from './WeatherWidget';

interface ChatHistoryItem {
  id: string;
  title: string;
  timestamp: string;
}

interface ChatSidebarProps {
  chatHistory: ChatHistoryItem[];
  activeChatId?: string | null;
  onChatSelect: (id: string) => void;
  onNewChat: () => void;
  onDeleteChat?: (id: string) => void;
  onAdminClick?: () => void;
  currentCrop?: string | null;
}

export function ChatSidebar({ 
  chatHistory, 
  activeChatId, 
  onChatSelect, 
  onNewChat, 
  onDeleteChat,
  onAdminClick,
  currentCrop 
}: ChatSidebarProps) {
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<string | null>(null);

  return (
    <motion.div
      initial={{ x: -280, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="w-[280px] h-screen flex flex-col relative overflow-hidden"
      style={{ backgroundColor: 'var(--dynamic-black)' }}
    >
      {/* Animated gradient overlay */}
      <motion.div
        className="absolute inset-0 opacity-10 pointer-events-none"
        style={{
          background: 'radial-gradient(circle at 50% 0%, var(--koopa-green), transparent 70%)',
        }}
        animate={{
          opacity: [0.05, 0.15, 0.05],
        }}
        transition={{
          duration: 4,
          repeat: Infinity,
          ease: "easeInOut",
        }}
      />

      {/* Admin Panel Button */}
      <motion.div
        className="p-2 border-b relative z-10"
        style={{ borderColor: 'var(--black-lacquer)' }}
      >
        <motion.button
          onClick={onAdminClick}
          className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm relative overflow-hidden group"
          style={{ backgroundColor: 'var(--black-lacquer)' }}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          <motion.div
            className="absolute inset-0 bg-white opacity-0 group-hover:opacity-10"
            transition={{ duration: 0.3 }}
          />
          <Shield className="w-4 h-4" style={{ color: 'var(--koopa-green)' }} />
          <span style={{ color: 'var(--zinc-dust)' }}>Admin Panel</span>
        </motion.button>
      </motion.div>

      {/* Weather Widget */}
      <WeatherWidget crop={currentCrop} />

      {/* Current Crop Display */}
      {currentCrop && (
        <motion.div
          className="px-3 py-2 border-b relative z-10"
          style={{ borderColor: 'var(--black-lacquer)' }}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <p className="text-xs" style={{ color: 'var(--zinc-dust)' }}>Current Crop:</p>
          <p className="text-sm font-medium" style={{ color: 'var(--koopa-green)' }}>
            {currentCrop.charAt(0).toUpperCase() + currentCrop.slice(1)}
          </p>
        </motion.div>
      )}

      {/* Header */}
      <div className="p-4 border-b relative z-10" style={{ borderColor: 'var(--black-lacquer)' }}>
        <motion.button
          onClick={onNewChat}
          className="w-full flex items-center gap-3 px-4 py-3 rounded-lg relative overflow-hidden group"
          style={{ backgroundColor: 'var(--koopa-green)' }}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          <motion.div
            className="absolute inset-0 bg-white opacity-0 group-hover:opacity-20"
            transition={{ duration: 0.3 }}
          />
          <motion.div
            animate={{ rotate: [0, 180, 360] }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          >
            <Plus className="w-5 h-5" style={{ color: 'var(--whitent)' }} />
          </motion.div>
          <span className="font-medium relative z-10" style={{ color: 'var(--whitent)' }}>New Chat</span>
          <motion.div
            className="absolute right-2"
            animate={{
              opacity: [0.5, 1, 0.5],
              scale: [1, 1.2, 1],
            }}
            transition={{
              duration: 2,
              repeat: Infinity,
              ease: "easeInOut",
            }}
          >
            <Sparkles className="w-4 h-4" style={{ color: 'var(--whitent)' }} />
          </motion.div>
        </motion.button>
      </div>

      {/* Chat History */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-2 relative z-10">
        {chatHistory.length === 0 ? (
          <p className="text-center text-xs" style={{ color: 'var(--zinc-dust)' }}>No chats yet</p>
        ) : (
          chatHistory.map((chat, index) => (
            <motion.div
              key={chat.id}
              initial={{ x: -50, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              transition={{ delay: index * 0.1, duration: 0.3 }}
              className="relative"
            >
              <motion.button
                onClick={() => onChatSelect(chat.id)}
                className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg transition-all group relative overflow-hidden ${
                  activeChatId === chat.id ? 'opacity-100' : 'opacity-70'
                }`}
                style={{
                  backgroundColor: activeChatId === chat.id ? 'var(--black-lacquer)' : 'transparent'
                }}
                whileHover={{
                  scale: 1.02,
                  backgroundColor: 'var(--black-lacquer)',
                }}
                whileTap={{ scale: 0.98 }}
              >
                {activeChatId === chat.id && (
                  <motion.div
                    className="absolute left-0 top-0 bottom-0 w-1 rounded-r"
                    style={{ backgroundColor: 'var(--koopa-green)' }}
                    layoutId="activeIndicator"
                    transition={{ type: "spring", stiffness: 300, damping: 30 }}
                  />
                )}
                <motion.div
                  animate={activeChatId === chat.id ? {
                    rotate: [0, 5, -5, 0],
                  } : {}}
                  transition={{ duration: 0.5 }}
                >
                  <MessageSquare className="w-4 h-4 flex-shrink-0" style={{ color: 'var(--zinc-dust)' }} />
                </motion.div>
                <div className="flex-1 text-left overflow-hidden">
                  <p className="truncate text-sm" style={{ color: 'var(--beluga)' }}>
                    {chat.title}
                  </p>
                  <p className="text-xs opacity-60" style={{ color: 'var(--zinc-dust)' }}>
                    {chat.timestamp}
                  </p>
                </div>
              </motion.button>
              {activeChatId === chat.id && (
                <motion.button
                  onClick={(e) => {
                    e.stopPropagation();
                    setShowDeleteConfirm(chat.id);
                  }}
                  initial={{ opacity: 0, scale: 0 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ duration: 0.2 }}
                  className="absolute right-2 top-1/2 -translate-y-1/2 p-1 hover:bg-red-500/20 rounded"
                >
                  <Trash2 className="w-4 h-4 text-red-500" />
                </motion.button>
              )}

              {/* Delete Confirmation */}
              {showDeleteConfirm === chat.id && (
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="absolute top-full left-0 right-0 bg-red-500 rounded-lg p-2 mt-1 z-50 text-xs text-white"
                >
                  <p className="mb-2">Delete this chat?</p>
                  <div className="flex gap-2">
                    <button
                      onClick={() => {
                        onDeleteChat?.(chat.id);
                        setShowDeleteConfirm(null);
                      }}
                      className="flex-1 px-2 py-1 bg-red-600 hover:bg-red-700 rounded"
                    >
                      Yes
                    </button>
                    <button
                      onClick={() => setShowDeleteConfirm(null)}
                      className="flex-1 px-2 py-1 bg-gray-700 hover:bg-gray-800 rounded"
                    >
                      No
                    </button>
                  </div>
                </motion.div>
              )}
            </motion.div>
          ))
        )}
      </div>

      {/* User Profile Section */}
      <motion.div
        className="p-4 border-t relative z-10"
        style={{ borderColor: 'var(--black-lacquer)' }}
        initial={{ y: 50, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.5, duration: 0.3 }}
      >
        <motion.div
          className="flex items-center gap-3 p-2 rounded-lg"
        >
          <motion.div
            className="w-8 h-8 rounded-full flex items-center justify-center relative"
            style={{ backgroundColor: 'var(--koopa-green)' }}
            whileHover={{ scale: 1.1 }}
          >
            <motion.div
              className="absolute inset-0 rounded-full"
              style={{ backgroundColor: 'var(--koopa-green)' }}
              initial={{ scale: 0, opacity: 0 }}
              whileHover={{ scale: 1.2, opacity: 0.3 }}
              transition={{ duration: 0.3 }}
            />
            <span className="text-sm relative z-10 text-white font-medium">F</span>
          </motion.div>
          <div className="flex-1">
            <p className="text-sm" style={{ color: 'var(--beluga)' }}>Farmer</p>
            <p className="text-xs" style={{ color: 'var(--zinc-dust)' }}>Ready to help</p>
          </div>
        </motion.div>
      </motion.div>
    </motion.div>
  );
}
