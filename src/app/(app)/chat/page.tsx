import GuardianChat from '@/components/guardian-chat';

export default function ChatPage() {
  return (
    <div className="container mx-auto py-6 max-w-4xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Guardian Angel Chat</h1>
        <p className="text-muted-foreground">
          Talk to your AI wellness companion. Share how you're feeling and get personalized support.
        </p>
      </div>
      <GuardianChat />
    </div>
  );
}
