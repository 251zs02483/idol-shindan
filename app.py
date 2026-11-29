import os
import hmac
from functools import wraps
from flask import Flask, render_template, request, jsonify, Response

app = Flask(__name__)

# ---------- Basic認証のID・パスワード ----------
# コードに直接書かず、環境変数から読む（GitHubに載せないため）
# 下の値はローカル練習用。公開時はRenderの環境変数で必ず上書きする
APP_USER = os.environ.get("APP_USER", "test")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "test1234")

# 回答として許可する値（これ以外はエラーにする）
CHOICES = {
    "generation": ["次世代", "エース"],
    "style": ["王道", "個性派"],
    "field": ["俳優", "バラエティー"],
    "area": ["東京", "関西"],
    "image": ["クール", "キュート"],
    "sport": ["野球", "サッカー"],
}

# メンバー情報（竹村の sport は None = 採点対象外）
MEMBERS = [
    {"name": "千井野 空翔", "reading": "ちいの くうと", "profile":"次世代を引っ張る存在",
     "traits": {"generation": "次世代", "style": "王道", "field": "バラエティー",
                "area": "東京", "image": "クール", "sport": "野球"}},
    {"name": "田仲 陽成", "reading": "たなか ひなり", "profile":"令和のケンティー",
     "traits": {"generation": "次世代", "style": "王道", "field": "俳優",
                "area": "東京", "image": "キュート", "sport": "サッカー"}},
    {"name": "深田 竜生", "reading": "ふかだ りゅうせい", "profile":"ACEsのメンバー",
     "traits": {"generation": "エース", "style": "王道", "field": "俳優",
                "area": "東京", "image": "クール", "sport": "サッカー"}},
    {"name": "濱出 顕斗", "reading": "はまで けんと", "profile":"愛称はハマケン",
     "traits": {"generation": "次世代", "style": "個性派", "field": "バラエティー",
                "area": "関西", "image": "クール", "sport": "サッカー"}},
    {"name": "竹村 実悟", "reading": "たけむら まさと", "profile":"特技「度胸」",
     "traits": {"generation": "次世代", "style": "個性派", "field": "バラエティー",
                "area": "東京", "image": "キュート", "sport": None}},
    {"name": "真弓 孟之", "reading": "まゆみ たけゆき", "profile":"憧れの先輩は村上信五",
     "traits": {"generation": "エース", "style": "王道", "field": "バラエティー",
                "area": "関西", "image": "キュート", "sport": "サッカー"}},
]


# ---------- Basic認証 ----------
def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        auth = request.authorization  # ブラウザが送ってきたID・パスワード
        ok = (
            auth is not None
            and hmac.compare_digest((auth.username or "").encode(), APP_USER.encode())
            and hmac.compare_digest((auth.password or "").encode(), APP_PASSWORD.encode())
        )
        if not ok:
            # 401 と WWW-Authenticate を返すと、ブラウザがログインのポップアップを出す
            return Response("認証が必要です", 401,
                            {"WWW-Authenticate": 'Basic realm="Idol Shindan"'})
        return view(*args, **kwargs)
    return wrapper


# ---------- ページ ----------
@app.route("/")
@login_required
def index():
    return render_template("index.html")


@app.route("/diagnose", methods=["POST"])
@login_required
def diagnose():
    answers = request.get_json(silent=True)

    # 入力チェック：辞書であること、6問すべてあること、値が選択肢のどれかであること
    if not isinstance(answers, dict):
        return jsonify({"error": "不正なデータです。"}), 400
    for key, allowed in CHOICES.items():
        if answers.get(key) not in allowed:
            return jsonify({"error": "すべての質問に正しく回答してください。"}), 400

    # 全メンバーの点数を計算
    results = []
    for member in MEMBERS:
        score, total, matched = 0, 0, []
        for key in CHOICES:
            member_value = member["traits"][key]
            if member_value is None:
                continue  # 採点対象外
            total += 1
            if answers[key] == member_value:
                score += 1
                matched.append(member_value)
        results.append({"name": member["name"], "reading": member["reading"],
                        "profile": member["profile"],
                        "score": score, "total": total, "matched": matched})

    # 最高点のメンバーを集める（同点でもエラーにならない）
    best_score = max(r["score"] for r in results)
    winners = [r for r in results if r["score"] == best_score]
    best = winners[0]                        # 同点なら先に登録されている人
    ties = [w["name"] for w in winners[1:]]  # 同点の他のメンバー

    # おすすめ理由
    if best["matched"]:
         reason = "「" + "」「".join(best["matched"]) + "」があなたの回答と一致しました"
    else:
        reason = "一致する項目はありませんでしたが、最も近いメンバーです。"
    if best["name"] == "竹村 実悟":
        reason += "（竹村は野球・サッカーの項目を採点しないため、5項目での判定）"

    # 全員のスコアを高い順に並べ替える（同点のときは登録順のまま）
    sorted_results = sorted(results, key=lambda r: r["score"], reverse=True)
    
    return jsonify({"name": best["name"], "reading": best["reading"],
                    "profile": best["profile"],
                    "score": best["score"], "total": best["total"],
                    "reason": reason, "ties": ties, "all_results": sorted_results})


# ---------- 安全のためのヘッダーを全ページに付ける ----------
@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"   # ファイル種類の誤判定を防ぐ
    response.headers["X-Frame-Options"] = "DENY"             # 他サイトへの埋め込みを禁止
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:"           # 自分のサイト以外のスクリプト等を禁止
    )
    return response


if __name__ == "__main__":
    app.run(debug=False)  # debug=True のまま公開すると危険
