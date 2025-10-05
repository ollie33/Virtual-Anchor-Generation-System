using UnityEngine;
using TMPro;

public class MarqueeManager : MonoBehaviour
{
    [Header("跑馬燈速度")]
    public float speed = 100f;

    private TextMeshProUGUI marqueeText;
    private RectTransform rect;
    private float startX;
    private float textWidth;
    private bool isActive = false;

    [Header("最後一段關鍵文字判斷")]
    [TextArea]
    public string triggerText = "以上就是今日關於";

    void Awake()
    {
        if (marqueeText == null)
        {
            marqueeText = GameObject.Find("MarqueeText")?.GetComponent<TextMeshProUGUI>();
        }

        if (marqueeText == null)
        {
            Debug.LogError("❌ MarqueeManager: 找不到 MarqueeText 元件！");
        }
        else
        {
            marqueeText.text = "";
            rect = marqueeText.GetComponent<RectTransform>();
        }
    }

    void Update()
    {
        if (!isActive || marqueeText == null) return;
        rect.anchoredPosition += Vector2.left * speed * Time.deltaTime;
        if (rect.anchoredPosition.x < -textWidth)
        {
            rect.anchoredPosition = new Vector2(startX, rect.anchoredPosition.y);
        }
    }

    public void CheckAndShowMarquee(string currentParagraph)
    {
        if (string.IsNullOrEmpty(currentParagraph) || isActive) return;

        if (currentParagraph.Contains(triggerText))
        {
            ShowMarquee("投資有風險，請理性投資");
        }
    }

    public void ShowMarquee(string message)
    {
        if (marqueeText == null) return;

        marqueeText.text = message;
        textWidth = marqueeText.preferredWidth;

        startX = Screen.width / 2 + textWidth;
        rect.anchoredPosition = new Vector2(startX, rect.anchoredPosition.y);

        isActive = true;
    }

    public void HideMarquee()
    {
        isActive = false;
        if (marqueeText != null) marqueeText.text = "";
    }
}
