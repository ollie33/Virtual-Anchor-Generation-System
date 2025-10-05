using UnityEngine;
using System.Collections;
using System.Collections.Generic;

public class action : MonoBehaviour {
    public TextAsset keyword; // 關鍵字
    public TextAsset script;  // 講稿
    public Animator animator; //動作
    private string scriptContent;

    private Dictionary<string, string> wordDictionary = new Dictionary<string, string>(); //關鍵字和動作
    private List<(string keyword, float time)> keywordTime = new List<(string, float)>(); //時間和動作

    private string currentStatus = "開始分析中...";

    public bool start;
    public bool always;
    public bool end;
    public bool good;
    public bool after;
    public bool bad;
    public bool down;
    public bool slow;
    public bool up;

    // 通知record.cs
    public delegate void DetectionFinished();
    public event DetectionFinished OnDetectionFinished;

    void Start() {
        animator = GetComponent<Animator>();
        scriptContent = script != null ? script.text : ""; //script!=null=>script.text or 空值
        
        LoadKeywordDictionary();
        ParseKeywordTime();
        Count();
//Debug.Log($"[Start] keywordTime.Count = {keywordTime.Count}, gameObject = {gameObject.name}");
    }

/*void Start() {  
    animator = GetComponent<Animator>();  
    if (animator == null) {  
        Debug.LogWarning("Animator not found on this GameObject. Please add an Animator component or assign it.");  
    }  

    scriptContent = script != null ? script.text : "";  
    if (keyword == null) {  
        Debug.LogWarning("Keyword TextAsset not assigned in Inspector.");  
    }  

    wordDictionary.Clear();  
    keywordTime.Clear();  

    LoadKeywordDictionary();  
    ParseKeywordTime();  
    Count();  

    // optional: 列印所有待觸發項目，便於檢查  
    for (int i = 0; i < keywordTime.Count; i++) {  
        var e = keywordTime[i];  
        Debug.Log($"keywordTime[{i}] = (keyword: '{e.keyword}', time: {e.time})");  
    }  
}*/  

    public void StartDetection() {
        keywordTime.Sort((a, b) => a.time.CompareTo(b.time)); //排序
        StartCoroutine(AnalyzeScript());
    }

    void Update(){
        animator.SetBool("start", start);
        animator.SetBool("always", always);
        animator.SetBool("end", end);
        animator.SetBool("good", good);
        animator.SetBool("after", after);
        animator.SetBool("bad", bad);
        animator.SetBool("down", down);
        animator.SetBool("slow", slow);
        animator.SetBool("up", up);
    }

    // 建立關鍵字對應表
    void LoadKeywordDictionary() {
        string[] keyWordLines = keyword.text.Split('\n');
        for(int i=0; i<keyWordLines.Length; i++){
            string[] keyWordParts = keyWordLines[i].Trim().Split('\t');
            if (keyWordParts.Length > 1){
                string keyword = keyWordParts[0];
                string action = keyWordParts[1];
                wordDictionary[keyword] = action;
            }
        }
    }

    // 估算時間點
    void Count(){
        int index = 0;
        foreach (var entry in wordDictionary){
            string keyword = entry.Key;
            string action = entry.Value;

            index = scriptContent.IndexOf(keyword, 0);
            while (index >= 0){
                float time = index / 4.9f;
                keywordTime.Add((action, time));
                Debug.Log($"偵測到關鍵字「{keyword}」，對應動作「{action}」，時間：{time}秒");
                index = scriptContent.IndexOf(keyword, index + 1);
            }
        }
    }

    void ParseKeywordTime(){
        string[] lines = keyword.text.Split('\n');
        for(int i=0; i<lines.Length; i++){
            string[] parts = lines[i].Trim().Split('\t');
            if (parts.Length > 1 && float.TryParse(parts[1], out float timing)){ //float.TryParse(parts[1], out float time)轉float存time
                keywordTime.Add((parts[0], timing)); // 添加到列表，而不是像字典那样赋值
            }
        }
    }

    /*void ResetActions() {
        start = false;
        good = false;
        after = false;
        bad = false;
        down = false;
        slow = false;
        up = false;
        end = false;
        always = false;
    }*/

    IEnumerator AnalyzeScript(){
        float currentTime = 0f;
//Debug.Log($"[AnalyzeScript] keywordTime.Count = {keywordTime.Count}, gameObject = {gameObject.name}");
//Debug.Log("00");
//Debug.Log($"keywordTime.Count = {keywordTime.Count}");
        always = true;

        foreach (var entry in keywordTime){
            float waitTime = entry.time - currentTime;
//Debug.Log("11");
            if (waitTime > 0){
//Debug.Log("22");
                Debug.Log($"目前時間 {currentTime:F1}s，等待 {waitTime:F1}s 到達時間 {entry.time}s");
                yield return new WaitForSeconds(waitTime); //等待
                currentTime = entry.time;
            }else if(waitTime < 0){
//Debug.Log("33");
                Debug.LogWarning($"關鍵字: {entry.keyword} 時間 {entry.time}的時間已過，略過該動作！");
                continue;
            }

            Debug.Log($"時間 {currentTime:F1}s - 觸發動作: {entry.keyword}");
            //ResetActions();
            if (entry.keyword == "start"){
                start = true;
                good = false;
                after = false;
                bad = false;
                down = false;
                slow = false;
                up = false;
                end = false;
                always = false;
            } else if (entry.keyword == "good"){
                good = true;
                start = false;
                after = false;
                bad = false;
                down = false;
                slow = false;
                up = false;
                end = false;
                always = false;
            } else if (entry.keyword == "after"){
                after = true;
                start = false;
                good = false;
                bad = false;
                down = false;
                slow = false;
                up = false;
                end = false;
                always = false;
            } else if (entry.keyword == "bad"){
                bad = true;
                start = false;
                good = false;
                after = false;
                down = false;
                slow = false;
                up = false;
                end = false;
                always = false;
            } else if (entry.keyword == "down"){
                down = true;
                start = false;
                good = false;
                after = false;
                bad = false;
                slow = false;
                up = false;
                end = false;
                always = false;
            } else if (entry.keyword == "slow"){
                slow = true;
                start = false;
                good = false;
                after = false;
                bad = false;
                down = false;
                up = false;
                end = false;
                always = false;
            } else if (entry.keyword == "up"){
                up = true;
                start = false;
                good = false;
                after = false;
                bad = false;
                down = false;
                slow = false;
                end = false;
                always = false;
            } else if (entry.keyword == "end"){
                end = true;
                start = false;
                good = false;
                after = false;
                bad = false;
                down = false;
                slow = false;
                up = false;
                always = false;
            }

            yield return new WaitForSeconds(3.0f);
            currentTime += 3.0f;
            //ResetActions();
            always = true;
            start = false;
            good = false;
            after = false;
            bad = false;
            down = false;
            slow = false;
            up = false;
            end = false;
        }
        OnDetectionFinished?.Invoke();
    }
}

