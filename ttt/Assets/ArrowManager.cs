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

    public void CheckKeywordAndShowArrow(string currentSentence, string fullParagraph)
    {
        if (string.IsNullOrEmpty(currentSentence) || arrowPrefab == null || canvasTransform == null)
            return;
 
        //ClearArrows();

        if (fullParagraph.Contains("各位觀眾，大家好"))
        {
            Debug.Log("進入：【各位觀眾】的判斷區塊");
            
            if (currentSentence.Contains("今日股價"))
            {
                StartCoroutine(ShowArrowCoroutine(new Vector2(-900, 160), 5f));
            }
            else if (currentSentence.Contains("成交量"))
            {
                StartCoroutine(ShowArrowCoroutine(new Vector2(-900, -360), 5f));
            }
        }
        else if (fullParagraph.Contains("從技術面"))
        {
            Debug.Log("進入：【從技術面來看】的判斷區塊");
            
            if (currentSentence.Contains("平均線"))
            {
                Debug.Log("進入：【平均線】的判斷區塊");
                StartCoroutine(ShowArrowCoroutine(new Vector2(-800, 270), 2f));
            }
            else if (currentSentence.Contains("MACD"))
            {
                StartCoroutine(ShowArrowCoroutine(new Vector2(-800, -110), 5f));
            }
            else if (currentSentence.Contains("RSI"))
            {
                StartCoroutine(ShowArrowCoroutine(new Vector2(-800, -380), 5f));
            }
        }
    }

    private IEnumerator ShowArrowCoroutine(Vector2 position, float duration)
    {
        ClearArrows();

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
