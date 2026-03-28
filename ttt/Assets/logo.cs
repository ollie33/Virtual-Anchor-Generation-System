using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;
using System.IO;

public class LogoManager : MonoBehaviour
{
    [Header("Logo 設定")]
    public Image logoPrefab;          
    public Transform canvasTransform; 
    public string scriptPath = "Assets/script/script.txt";
    //public float showDuration = 5f;   

    private List<Image> activeLogos = new List<Image>();

    void Start(){
        Debug.Log("🟢 LogoManager 啟動");
        if (File.Exists(scriptPath)){
            string textContent = File.ReadAllText(scriptPath, System.Text.Encoding.UTF8);
            Debug.Log($"📖 成功讀取 script.txt：\n{textContent}");

            // 檢查關鍵字
            CheckKeywordAndShowLogo(textContent);
        }else{
            Debug.LogWarning($"⚠️ 找不到講稿檔案：{scriptPath}");
        }
    }


    public void CheckKeywordAndShowLogo(string paragraph)
    {
        if (string.IsNullOrEmpty(paragraph) || logoPrefab == null || canvasTransform == null)
            return;

        ClearLogos();

        if (paragraph.Contains("台積電")){
            ShowLogo("台積電", new Vector2(-900, 450), 150f, 130f);
        }else if (paragraph.Contains("台塑")){
            ShowLogo("台塑", new Vector2(-880, 450), 120f, 100f);
        }else if (paragraph.Contains("台泥")){
            ShowLogo("台泥", new Vector2(-880, 450), 120f, 100f);
        }else if (paragraph.Contains("中華電")){
            ShowLogo("中華電", new Vector2(-890, 450), 150f, 100f);
        }else if (paragraph.Contains("中鋼")){
            ShowLogo("中鋼", new Vector2(-890, 450), 150f, 80f);
        }else if (paragraph.Contains("可成")){
            ShowLogo("可成", new Vector2(-880, 450), 150f, 100f);
        }else if (paragraph.Contains("台化")){
            ShowLogo("台化", new Vector2(-780, 450), 300f, 100f);
        }else if (paragraph.Contains("台達電")){
            ShowLogo("台達電", new Vector2(-895, 450), 140f, 120f);
        }else if (paragraph.Contains("台灣高鐵")){
            ShowLogo("台灣高鐵", new Vector2(-900, 450), 160f, 120f);
        }else if (paragraph.Contains("正新")){
            ShowLogo("正新", new Vector2(-890, 450), 135f, 100f);
        }else if (paragraph.Contains("亞泥")){
            ShowLogo("亞泥", new Vector2(-880, 450), 120f, 80f);
        }else if (paragraph.Contains("亞德客-KY")){
            ShowLogo("亞德客-KY", new Vector2(-880, 450), 120f, 80f);
        }else if (paragraph.Contains("佳必琪")){
            ShowLogo("佳必琪", new Vector2(-880, 450), 120f, 80f);
        }else if (paragraph.Contains("和泰車")){
            ShowLogo("和泰車", new Vector2(-895, 450), 140f, 120f);
        }else if (paragraph.Contains("南亞")){
            ShowLogo("南亞", new Vector2(-880, 450), 120f, 120f);
        }else if (paragraph.Contains("南亞科")){
            ShowLogo("南亞科", new Vector2(-880, 450), 100f, 30f);
        }else if (paragraph.Contains("研華")){
            ShowLogo("研華", new Vector2(-890, 450), 135f, 30f);
        }else if (paragraph.Contains("國巨")){
            ShowLogo("國巨", new Vector2(-895, 450), 140f, 120f);
        }else if (paragraph.Contains("統一")){
            ShowLogo("統一", new Vector2(-890, 450), 135f, 120f);
        }else if (paragraph.Contains("華碩")){
            ShowLogo("華碩", new Vector2(-890, 450), 120f, 120f);
        }else if (paragraph.Contains("瑞昱")){
            ShowLogo("瑞昱", new Vector2(-890, 450), 135f, 100f);
        }else if (paragraph.Contains("彰銀")){
            ShowLogo("彰銀", new Vector2(-895, 450), 150f, 150f);
        }else if (paragraph.Contains("遠東新")){
            ShowLogo("遠東新", new Vector2(-870, 450), 180f, 50f);
        }else if (paragraph.Contains("廣達")){
            ShowLogo("廣達", new Vector2(-895, 450), 140f, 80f);
        }else if (paragraph.Contains("聯發科")){
            ShowLogo("聯發科", new Vector2(-890, 450), 135f, 80f);
        }else if (paragraph.Contains("聯電")){
            ShowLogo("聯電", new Vector2(-890, 450), 135f, 80f);
        }else if (paragraph.Contains("鴻海")){
            ShowLogo("鴻海", new Vector2(-880, 450), 120f, 120f);
        }
    }

    private void ShowLogo(string companyName, Vector2 position, float width, float height)
{
    Sprite logoSprite = Resources.Load<Sprite>("logo/" + companyName);
    if (logoSprite == null)
    {
        Debug.LogWarning($"❌ 找不到圖片：logo/{companyName}.png");
        return;
    }

    Debug.Log($"✅ 成功載入圖片：{companyName}");

    Image newLogo = Instantiate(logoPrefab, canvasTransform);
    newLogo.sprite = logoSprite;
    newLogo.gameObject.SetActive(true);

    RectTransform rect = newLogo.GetComponent<RectTransform>();
    rect.anchoredPosition = position; //位置
    rect.sizeDelta = new Vector2(width, height); //寬高
    rect.localScale = Vector3.one; //保持縮放為1

    activeLogos.Add(newLogo);
    //StartCoroutine(HideLogoAfterDelay(newLogo, showDuration));
}


    private IEnumerator HideLogoAfterDelay(Image logo, float delay)
    {
        yield return new WaitForSeconds(delay);
        if (logo != null)
        {
            activeLogos.Remove(logo);
            Destroy(logo.gameObject);
        }
    }

    public void ClearLogos()
    {
        foreach (var l in activeLogos)
        {
            if (l != null) Destroy(l.gameObject);
        }
        activeLogos.Clear();
    }
}
