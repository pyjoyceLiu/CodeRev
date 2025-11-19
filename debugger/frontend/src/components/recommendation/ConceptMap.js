import React from "react";
import styles from "./ConceptMap.module.css";

const staticConcepts = [
  { id: "C1", name: "變數與輸入輸出", x: 100, y: 200 },
  { id: "C2", name: "數值與字串資料", x: 300, y: 100 },
  { id: "C3", name: "List 列表", x: 300, y: 300 },
  { id: "C4", name: "條件判斷", x: 500, y: 70 },
  { id: "C5", name: "for 迴圈", x: 700, y: 50 },
  { id: "C6", name: "while 迴圈", x: 700, y: 150 },
  { id: "C7", name: "字典", x: 700, y: 250 },
  { id: "C8", name: "函式", x: 900, y: 200 },
];

const staticConnections = [
  { from: "C1", to: "C2" },
  { from: "C1", to: "C3" },
  { from: "C2", to: "C4" },
  { from: "C3", to: "C4" },
  { from: "C3", to: "C7" },
  { from: "C4", to: "C5" },
  { from: "C4", to: "C6" },
  { from: "C5", to: "C8" },
  { from: "C6", to: "C8" },
  { from: "C7", to: "C8" },
];

function ConceptMap({ remedialContent }) {
  if (!remedialContent || !remedialContent.learned_concepts || !remedialContent.gpt_concepts) {
    return <p className={styles.error}>補救教材尚未生成或無內容。</p>;
  }

  const learnedConcepts = remedialContent.learned_concepts || [];
  const errorRelatedConcepts = remedialContent.gpt_concepts || [];

  console.log("[ConceptMap] Learned Concepts:", learnedConcepts);
  console.log("[ConceptMap] Error Related Concepts:", errorRelatedConcepts);

  const isNodeVisible = (nodeId) =>
    learnedConcepts.includes(nodeId) || errorRelatedConcepts.includes(nodeId);

  const getNodeColor = (nodeId) => {
    if (!learnedConcepts.includes(nodeId)) return null; // 未學習節點不顯示
    return errorRelatedConcepts.includes(nodeId) ? "lightcoral" : "white";
  };

  const getVisibleConnections = () =>
    staticConnections.filter(
      (connection) =>
        isNodeVisible(connection.from) &&
        isNodeVisible(connection.to) &&
        learnedConcepts.includes(connection.from) &&
        learnedConcepts.includes(connection.to)
    );

  return (
    <div className={styles.conceptMap}>
      {learnedConcepts.length === 0 && errorRelatedConcepts.length === 0 ? (
        <p>目前尚無可顯示的概念地圖。</p>
      ) : (
        <svg width="1000" height="400">
          {/* 繪製連線 */}
          {getVisibleConnections().map((connection, index) => {
            const fromNode = staticConcepts.find((c) => c.id === connection.from);
            const toNode = staticConcepts.find((c) => c.id === connection.to);

            return (
              <line
                key={index}
                x1={fromNode.x}
                y1={fromNode.y}
                x2={toNode.x}
                y2={toNode.y}
                stroke="black"
                strokeWidth="2"
              />
            );
          })}

          {/* 繪製節點 */}
          {staticConcepts.map((concept) => {
            const fillColor = getNodeColor(concept.id);
            if (!fillColor) return null; // 尚未學習且不錯誤相關，節點不顯示

            const lines = concept.name.split(/(?<=與)/); // 將節點名稱分割為多行
            return (
              <g key={concept.id}>
                <circle
                  cx={concept.x}
                  cy={concept.y}
                  r={40}
                  fill={fillColor}
                  stroke="black"
                  strokeWidth="2"
                />
                {lines.map((line, index) => (
                  <text
                    key={index}
                    x={concept.x}
                    y={concept.y + (index - (lines.length - 1) / 2) * 18}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fontSize="12"
                  >
                    {line}
                  </text>
                ))}
              </g>
            );
          })}
        </svg>
      )}
    </div>
  );
}

export default ConceptMap;
