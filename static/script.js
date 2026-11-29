const form = document.getElementById("quiz-form");
const resultBox = document.getElementById("result");
const errorMessage = document.getElementById("error-message");

// 「診断する」ボタンが押されたとき
form.addEventListener("submit", async function (event) {
  event.preventDefault();          // ページが再読み込みされるのを防ぐ
  errorMessage.textContent = "";

  // フォームの回答を { generation: "次世代", style: "王道", ... } の形にまとめる
  const formData = new FormData(form);
  const answers = Object.fromEntries(formData.entries());

  try {
    // サーバー（app.py の /diagnose）に回答を送る
    const response = await fetch("/diagnose", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(answers),
    });

    const data = await response.json();

    if (!response.ok) {
      errorMessage.textContent = data.error;
      return;
    }

    showResult(data);
  } catch (error) {
    errorMessage.textContent = "通信に失敗しました。サーバーが起動しているか確認してください。";
  }
});

// 結果を画面に表示する
function showResult(data) {
  document.getElementById("result-name").textContent = data.name;
  document.getElementById("result-reading").textContent = "（" + data.reading + "）";
  document.getElementById("result-profile").textContent = data.profile;
  document.getElementById("result-score").textContent =
    "一致度 " + data.score + " / " + data.total;
  document.getElementById("result-reason").textContent = data.reason;

  // 同点のメンバーがいる場合だけ表示
  const tiesElement = document.getElementById("result-ties");
  if (data.ties.length > 0) {
    tiesElement.textContent = "同点: " + data.ties.join("、") + " も同じ点数でした。";
  } else {
    tiesElement.textContent = "";
  }

  // 全員のスコア一覧を作る
  const list = document.getElementById("score-list");
  list.innerHTML = "";
  data.all_results.forEach(function (member) {
    const item = document.createElement("li");
    item.textContent = member.name + "：" + member.score + " / " + member.total;
    list.appendChild(item);
  });

  form.classList.add("hidden");         // 質問を隠す
  resultBox.classList.remove("hidden"); // 結果を出す
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// 「もう一度診断する」ボタン
document.getElementById("retry-button").addEventListener("click", function () {
  form.reset();                         // 回答をリセット
  resultBox.classList.add("hidden");
  form.classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
});
