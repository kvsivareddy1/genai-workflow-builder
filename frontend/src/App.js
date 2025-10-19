import React, { useState } from "react";
import MyStacks from "./pages/MyStacks";
import WorkflowBuilder from "./components/WorkflowBuilder";
import ChatModal from "./components/ChatModal";
import "./App.css";

function App() {
  const [currentView, setCurrentView] = useState("stacks"); // 'stacks' or 'editor'
  const [currentStackId, setCurrentStackId] = useState(null);
  const [showChat, setShowChat] = useState(false);
  const [workflow, setWorkflow] = useState(null);

  const handleEditStack = (stackId) => {
    setCurrentStackId(stackId);
    setCurrentView("editor");
  };

  const handleBackToStacks = () => {
    setCurrentView("stacks");
    setCurrentStackId(null);
  };

  const handleBuildStack = (workflowData) => {
    setWorkflow(workflowData);
    alert('Workflow validated successfully! Click "Chat with Stack" to test.');
  };

  const handleChatWithStack = () => {
    if (!workflow) {
      alert("Please build a workflow first!");
      return;
    }
    setShowChat(true);
  };

  return (
    <div className="App">
      {currentView === "stacks" ? (
        <MyStacks onEditStack={handleEditStack} />
      ) : (
        <>
          <header className="bg-gradient-to-r from-green-500 to-green-600 text-white p-4 shadow-lg">
            <div className="container mx-auto flex justify-between items-center">
              <div className="flex items-center gap-3">
                <button
                  onClick={handleBackToStacks}
                  className="bg-white text-green-600 rounded-lg px-4 py-2 font-semibold hover:bg-green-50 transition"
                >
                  ← Back
                </button>
                <div className="bg-white text-green-600 rounded-full w-10 h-10 flex items-center justify-center font-bold">
                  G
                </div>
                <h1 className="text-2xl font-bold">GenAI Stack Builder</h1>
              </div>
              <div className="flex gap-3">
                <button
                  onClick={() => handleBuildStack(workflow)}
                  className="bg-white text-green-600 px-6 py-2 rounded-lg font-semibold hover:bg-green-50 transition"
                >
                  Build Stack
                </button>
                <button
                  onClick={handleChatWithStack}
                  className="bg-green-700 text-white px-6 py-2 rounded-lg font-semibold hover:bg-green-800 transition"
                >
                  Chat with Stack
                </button>
              </div>
            </div>
          </header>

          <WorkflowBuilder
            onWorkflowChange={setWorkflow}
            stackId={currentStackId}
          />

          {showChat && (
            <ChatModal
              workflow={workflow}
              workflowId={currentStackId}
              onClose={() => setShowChat(false)}
            />
          )}
        </>
      )}
    </div>
  );
}

export default App;
