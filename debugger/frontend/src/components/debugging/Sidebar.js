import React, { useState, useEffect } from "react";
import axios from "axios";
import styles from "./Sidebar.module.css"; // 使用 CSS Modules

const chapters = [
  { id: "C1", title: "Chapter 1: 變數與輸入輸出" },
  { id: "C2", title: "Chapter 2: 數值資料與字串資料" },
  { id: "C3", title: "Chapter 3: List串列資料型態" },
  { id: "C4", title: "Chapter 4: if條件判斷" },
  { id: "C5", title: "Chapter 5: for迴圈" },
  { id: "C6", title: "Chapter 6: while迴圈" },
  // { id: "C7", title: "Chapter 7: Set" },
  // { id: "C8", title: "Chapter 8: Tuple" },
  { id: "C7", title: "Chapter 7: dict字典" },
  { id: "C8", title: "Chapter 8: 函式定義與應用" },
  { id: "P1", title: "西洋棋" },
];

function Sidebar({ onProblemSelect, base_url }) {
  const [problems, setProblems] = useState({});
  const [expanded, setExpanded] = useState({});

  useEffect(() => {
    async function fetchProblems() {
      const fetchedProblems = {};
      for (const chapter of chapters) {
        try {
          const response = await axios.get(
            `${base_url}/problems/chapter/${chapter.id}`
          );
          fetchedProblems[chapter.id] = response.data;
        } catch (error) {
          console.error(`Error fetching problems for ${chapter.id}:`, error);
          fetchedProblems[chapter.id] = [];
        }
      }
      setProblems(fetchedProblems);
    }
    fetchProblems();
  }, []);

  const toggleExpand = (chapterId) => {
    setExpanded((prev) => ({
      ...prev,
      [chapterId]: !prev[chapterId],
    }));
  };

  return (
    <div className={styles.sidebar}>
      {chapters.map((chapter) => (
        <div key={chapter.id} className={styles.chapterSection}>
          <div
            className={styles.chapterTitle}
            onClick={() => toggleExpand(chapter.id)}
          >
            {chapter.title}
          </div>
          {expanded[chapter.id] && (
            <div className={styles.problemList}>
              {problems[chapter.id]?.length > 0 ? (
                problems[chapter.id].map((problem) => (
                  <div
                    key={problem._id}
                    className={styles.problemTitle}
                    onClick={() => onProblemSelect(problem._id)}
                  >
                    {problem._id} {problem.title}
                  </div>
                ))
              ) : (
                <div className={styles.noProblems}>No problems available</div>
              )}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

export default Sidebar;
