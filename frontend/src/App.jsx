import React from 'react'
import LogInteractionForm from './components/LogInteractionForm'
import AIAssistantChat from './components/AIAssistantChat'

function App() {
  return (
    <div className="flex h-screen w-full bg-gray-100 font-sans">
      <div className="flex-1 max-w-[60%]">
        <LogInteractionForm />
      </div>
      <div className="flex-1 max-w-[40%]">
        <AIAssistantChat />
      </div>
    </div>
  )
}

export default App
