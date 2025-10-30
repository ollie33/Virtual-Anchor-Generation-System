using UnityEngine;
using UnityEngine.UI;
using System.Collections;
using System.Collections.Generic;

public class ArrowManager : MonoBehaviour
{
    [Header("箭頭設定")]
    public Image arrowPrefab;
    public Transform canvasTransform;

    private List<Image> activeArrows = new List<Image>();

    public void CheckKeywordAndShowArrow(string paragraph)
    {
        if (string.IsNullOrEmpty(paragraph) || arrowPrefab == null || canvasTransform == null)
            return;

        ClearArrows();

        if (paragraph.Contains("今日股價"))
        {
            StartCoroutine(ShowArrowCoroutine(new Vector2(-900, 160), 5f));
        }
        else if (paragraph.Contains("成交量"))
        {
            StartCoroutine(ShowArrowCoroutine(new Vector2(-900, -360), 5f));
        }
        else if (paragraph.Contains("均線"))
        { 
            StartCoroutine(ShowArrowCoroutine(new Vector2(-800, 270), 2f));
        }
        else if (paragraph.Contains("MACD"))
        {
            StartCoroutine(ShowArrowCoroutine(new Vector2(-800, -110), 5f));
        }
        else if (paragraph.Contains("RSI"))
        {
            StartCoroutine(ShowArrowCoroutine(new Vector2(-800, -380), 5f));
        }
    }

    private IEnumerator ShowArrowCoroutine(Vector2 position, float duration)
    {
        Image arrow = Instantiate(arrowPrefab, canvasTransform);
        arrow.gameObject.SetActive(true);

        RectTransform rect = arrow.GetComponent<RectTransform>();
        rect.anchoredPosition = position;
        rect.localScale = Vector3.one;

        arrow.color = Color.red;
        activeArrows.Add(arrow);

        yield return new WaitForSeconds(duration);

        if (arrow != null) Destroy(arrow.gameObject);
        activeArrows.Remove(arrow);
    }

    public void ClearArrows()
    {
        foreach (var a in activeArrows)
        {
            if (a != null) Destroy(a.gameObject);
        }
        activeArrows.Clear();
    }
}
