using UnityEngine;
using UnityEngine.UI;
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

        //ClearArrows();

        if (paragraph.Contains("MACD"))
        {
            ShowArrow();
        }
    }

    private void ShowArrow()
    {
        Image arrow = Instantiate(arrowPrefab, canvasTransform);
        arrow.gameObject.SetActive(true);

        RectTransform rect = arrow.GetComponent<RectTransform>();
        rect.anchoredPosition = new Vector2(450, 300);
        rect.localScale = Vector3.one;

        arrow.color = Color.red;

        activeArrows.Add(arrow);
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
