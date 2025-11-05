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
    public float showDuration = 5f;   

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
            ShowLogo("台積電", new Vector2(-650, 350), 350f, 300f);
        }else if (paragraph.Contains("台塑")){
            ShowLogo("台塑", new Vector2(-600, 380), 200f, 200f);
        }else if (paragraph.Contains("台泥")){
            ShowLogo("台泥", new Vector2(-600, 380), 200f, 200f);
        }else if (paragraph.Contains("中華電")){
            ShowLogo("中華電", new Vector2(-650, 350), 450f, 300f);
        }else if (paragraph.Contains("中鋼")){
            ShowLogo("中鋼", new Vector2(-580, 380), 400f, 100f);
        }else if (paragraph.Contains("可成")){
            ShowLogo("可成", new Vector2(-600, 380), 400f, 400f);
        }else if (paragraph.Contains("台化")){
            ShowLogo("台化", new Vector2(-500, 430), 600f, 150f);
        }else if (paragraph.Contains("台達電")){
            ShowLogo("台達電", new Vector2(-600, 430), 400f, 400f);
        }else if (paragraph.Contains("台灣高鐵")){
            ShowLogo("台灣高鐵", new Vector2(-600, 400), 400f, 400f);
        }else if (paragraph.Contains("正新")){
            ShowLogo("正新", new Vector2(-600, 400), 300f, 200f);
        }else if (paragraph.Contains("亞泥")){
            ShowLogo("亞泥", new Vector2(-600, 350), 300f, 200f);
        }else if (paragraph.Contains("亞德客-KY")){
            ShowLogo("亞德客-KY", new Vector2(-650, 350), 300f, 300f);
        }else if (paragraph.Contains("佳必琪")){
            ShowLogo("佳必琪", new Vector2(-600, 350), 300f, 300f);
        }else if (paragraph.Contains("和泰車")){
            ShowLogo("和泰車", new Vector2(-600, 350), 400f, 300f);
        }else if (paragraph.Contains("南亞科")){
            ShowLogo("南亞科", new Vector2(-550, 400), 400f, 100f);
        }else if (paragraph.Contains("研華")){
            ShowLogo("研華", new Vector2(-500, 400), 500f, 80f);
        }else if (paragraph.Contains("國巨")){
            ShowLogo("國巨", new Vector2(-550, 400), 500f, 200f);
        }else if (paragraph.Contains("統一")){
            ShowLogo("統一", new Vector2(-600, 350), 300f, 300f);
        }else if (paragraph.Contains("華碩")){
            ShowLogo("華碩", new Vector2(-600, 350), 300f, 300f);
        }else if (paragraph.Contains("瑞昱")){
            ShowLogo("瑞昱", new Vector2(-600, 350), 300f, 200f);
        }else if (paragraph.Contains("彰銀")){
            ShowLogo("彰銀", new Vector2(-600, 350), 500f, 500f);
        }else if (paragraph.Contains("遠東新")){
            ShowLogo("遠東新", new Vector2(-500, 400), 550f, 100f);
        }else if (paragraph.Contains("廣達")){
            ShowLogo("廣達", new Vector2(-570, 400), 400f, 100f);
        }else if (paragraph.Contains("聯發科")){
            ShowLogo("聯發科", new Vector2(-570, 400), 400f, 200f);
        }else if (paragraph.Contains("聯電")){
            ShowLogo("聯電", new Vector2(-570, 400), 400f, 200f);
        }else if (paragraph.Contains("鴻海")){
            ShowLogo("鴻海", new Vector2(-600, 350), 500f, 350f);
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
    StartCoroutine(HideLogoAfterDelay(newLogo, showDuration));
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
