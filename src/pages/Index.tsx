import { useRef, useEffect } from "react";
import { ChatHeader } from "@/components/ChatHeader";
import { ChatMessage } from "@/components/ChatMessage";
import { ChatInput } from "@/components/ChatInput";
import { WelcomeScreen } from "@/components/WelcomeScreen";
import { CoursesPanel } from "@/components/CoursesPanel";
import { HiringToolkit } from "@/components/HiringToolkit";
import { useCareerChat } from "@/hooks/useCareerChat";

const Index = () => {
  const { messages, isLoading, sendMessage, clearMessages } = useCareerChat();
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const hasMessages = messages.length > 0;

  return (
    <>
      <div 
        className="flex h-screen bg-gradient-subtle"
      >
        {/* Left 1/2 - Chat */}
        <div className="w-1/2 flex flex-col border-r border-border">
          <ChatHeader hasMessages={hasMessages} onClear={clearMessages} />

          <div 
            ref={scrollRef}
            className="flex-1 overflow-y-auto"
          >
            {!hasMessages ? (
              <WelcomeScreen onSuggestionClick={sendMessage} />
            ) : (
              <div className="max-w-2xl mx-auto px-4 py-6 space-y-6">
                {messages.map((message, index) => (
                  <ChatMessage
                    key={index}
                    role={message.role}
                    content={message.content}
                    isStreaming={isLoading && index === messages.length - 1 && message.role === "assistant"}
                  />
                ))}
              </div>
            )}
          </div>

          <div className="border-t border-border bg-card/80 backdrop-blur-sm">
            <div className="max-w-2xl mx-auto px-4 py-4">
              <ChatInput onSend={sendMessage} isLoading={isLoading} />
            </div>
          </div>
        </div>

        {/* Right 1/2 - Hiring Toolkit (top) + Courses (bottom) */}
        <div className="w-1/2 flex flex-col">
          <div className="flex-shrink-0">
            <HiringToolkit />
          </div>
          <div className="flex-1 overflow-hidden border-t border-border">
            <CoursesPanel />
          </div>
        </div>
      </div>

    </>
  );
};

export default Index;
