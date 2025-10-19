import React, { useState, useCallback } from "react";
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
} from "reactflow";
import "reactflow/dist/style.css";
import ComponentPanel from "./ComponentPanel";
import ConfigPanel from "./ConfigPanel";
import UserQueryNode from "./nodes/UserQueryNode";
import KnowledgeBaseNode from "./nodes/KnowledgeBaseNode";
import LLMEngineNode from "./nodes/LLMEngineNode";
import OutputNode from "./nodes/OutputNode";

const nodeTypes = {
  userQuery: UserQueryNode,
  knowledgeBase: KnowledgeBaseNode,
  llmEngine: LLMEngineNode,
  output: OutputNode,
};

const WorkflowBuilder = ({ onWorkflowChange, stackId }) => {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState(null);

  React.useEffect(() => {
    if (stackId) {
      loadWorkflow(stackId);
    }
  }, [stackId]);

  const loadWorkflow = async (id) => {
    try {
      const response = await fetch(`http://localhost:8000/api/workflows/${id}`);
      const data = await response.json();
      if (data.nodes) setNodes(data.nodes);
      if (data.edges) setEdges(data.edges);
    } catch (error) {
      console.error("Error loading workflow:", error);
    }
  };

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const onDrop = useCallback(
    (event) => {
      event.preventDefault();

      const type = event.dataTransfer.getData("application/reactflow");
      const position = {
        x: event.clientX - 250,
        y: event.clientY - 100,
      };

      const newNode = {
        id: `${type}-${Date.now()}`,
        type,
        position,
        data: {
          label: type.replace(/([A-Z])/g, " $1").trim(),
          config: {},
        },
      };

      setNodes((nds) => nds.concat(newNode));
    },
    [setNodes]
  );

  const onDragOver = useCallback((event) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
  }, []);

  const onNodeClick = useCallback((event, node) => {
    setSelectedNode(node);
  }, []);

  const updateNodeConfig = (nodeId, config) => {
    setNodes((nds) =>
      nds.map((node) => {
        if (node.id === nodeId) {
          return {
            ...node,
            data: {
              ...node.data,
              config: config,
            },
          };
        }
        return node;
      })
    );
  };

  React.useEffect(() => {
    onWorkflowChange({ nodes, edges });
  }, [nodes, edges, onWorkflowChange]);

  return (
    <div className="flex h-screen">
      <ComponentPanel />

      <div className="flex-1 bg-gray-50">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onDrop={onDrop}
          onDragOver={onDragOver}
          onNodeClick={onNodeClick}
          nodeTypes={nodeTypes}
          fitView
        >
          <Controls />
          <MiniMap />
          <Background variant="dots" gap={12} size={1} />
        </ReactFlow>
      </div>

      {selectedNode && (
        <ConfigPanel
          node={selectedNode}
          onConfigUpdate={updateNodeConfig}
          onClose={() => setSelectedNode(null)}
        />
      )}
    </div>
  );
};

export default WorkflowBuilder;

// import React, { useState, useCallback } from "react";
// import ReactFlow, {
//   MiniMap,
//   Controls,
//   Background,
//   useNodesState,
//   useEdgesState,
//   addEdge,
// } from "reactflow";
// import "reactflow/dist/style.css";
// import ComponentPanel from "./ComponentPanel";
// import ConfigPanel from "./ConfigPanel";

// // Custom node types
// import UserQueryNode from "./nodes/UserQueryNode";
// import KnowledgeBaseNode from "./nodes/KnowledgeBaseNode";
// import LLMEngineNode from "./nodes/LLMEngineNode";
// import OutputNode from "./nodes/OutputNode";

// const nodeTypes = {
//   userQuery: UserQueryNode,
//   knowledgeBase: KnowledgeBaseNode,
//   llmEngine: LLMEngineNode,
//   output: OutputNode,
// };

// const WorkflowBuilder = ({ onWorkflowChange }) => {
//   const [nodes, setNodes, onNodesChange] = useNodesState([]);
//   const [edges, setEdges, onEdgesChange] = useEdgesState([]);
//   const [selectedNode, setSelectedNode] = useState(null);

//   const onConnect = useCallback(
//     (params) => setEdges((eds) => addEdge(params, eds)),
//     [setEdges]
//   );

//   const onDrop = useCallback(
//     (event) => {
//       event.preventDefault();

//       const type = event.dataTransfer.getData("application/reactflow");
//       const position = {
//         x: event.clientX - 250,
//         y: event.clientY - 100,
//       };

//       const newNode = {
//         id: `${type}-${Date.now()}`,
//         type,
//         position,
//         data: {
//           label: type.replace(/([A-Z])/g, " $1").trim(),
//           config: {},
//         },
//       };

//       setNodes((nds) => nds.concat(newNode));
//     },
//     [setNodes]
//   );

//   const onDragOver = useCallback((event) => {
//     event.preventDefault();
//     event.dataTransfer.dropEffect = "move";
//   }, []);

//   const onNodeClick = useCallback((event, node) => {
//     setSelectedNode(node);
//   }, []);

//   const updateNodeConfig = (nodeId, config) => {
//     setNodes((nds) =>
//       nds.map((node) => {
//         if (node.id === nodeId) {
//           return {
//             ...node,
//             data: {
//               ...node.data,
//               config: config,
//             },
//           };
//         }
//         return node;
//       })
//     );
//   };

//   // Workflow change notify cheyandi
//   React.useEffect(() => {
//     onWorkflowChange({ nodes, edges });
//   }, [nodes, edges, onWorkflowChange]);

//   return (
//     <div className="flex h-screen">
//       {/* Left Panel - Component Library */}
//       <ComponentPanel />

//       {/* Center - Workflow Canvas */}
//       <div className="flex-1 bg-gray-50">
//         <ReactFlow
//           nodes={nodes}
//           edges={edges}
//           onNodesChange={onNodesChange}
//           onEdgesChange={onEdgesChange}
//           onConnect={onConnect}
//           onDrop={onDrop}
//           onDragOver={onDragOver}
//           onNodeClick={onNodeClick}
//           nodeTypes={nodeTypes}
//           fitView
//         >
//           <Controls />
//           <MiniMap />
//           <Background variant="dots" gap={12} size={1} />
//         </ReactFlow>
//       </div>

//       {/* Right Panel - Configuration */}
//       {selectedNode && (
//         <ConfigPanel
//           node={selectedNode}
//           onConfigUpdate={updateNodeConfig}
//           onClose={() => setSelectedNode(null)}
//         />
//       )}
//     </div>
//   );
// };

// export default WorkflowBuilder;
