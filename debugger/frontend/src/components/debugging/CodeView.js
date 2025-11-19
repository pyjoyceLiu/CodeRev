import React from "react";
import styles from "./CodeView.module.css";

function CodeView({ studentCode, result }) {
  if (studentCode) {
    console.log("studentCode:", studentCode);
    console.log("result:", result);
  } else {
    console.log("data is undefined or null");
  }

  return (
    <div className={styles.codeView}>
      <div className={styles.codeSection}>
        <h3>OJ 程式碼</h3>
        {studentCode && (
          <pre className={styles.code}>{studentCode}</pre>
        ) }
      </div>
      {result && (
        <div className={styles.errorSection}>
          <h3>執行結果</h3>
          <pre className={styles.errorMessage}>{result}</pre>
        </div>
      )}
    </div>
  );
}

export default CodeView;
