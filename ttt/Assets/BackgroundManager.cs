using UnityEngine;
using UnityEngine.UI;
using System.IO;

public class BackgroundManager : MonoBehaviour
{
    public Image backgroundImage;
    public string imageFolderPath = "Assets/backgrounds";
    private Sprite originalSprite;

    void Start()
    {
        originalSprite = backgroundImage.sprite;
        ChangeBackground("1.jpg"); // 永遠載入 1.jpg
    }

    void ChangeBackground(string imageName)
    {
        string fullPath = Path.Combine(imageFolderPath, imageName);
        if (File.Exists(fullPath))
        {
            byte[] imageData = File.ReadAllBytes(fullPath);
            Texture2D texture = new Texture2D(2, 2);
            texture.LoadImage(imageData);
            Sprite sprite = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height), new Vector2(0.5f, 0.5f));
            backgroundImage.sprite = sprite;
            Debug.Log("✅ 已載入背景：" + imageName);
        }
        else
        {
            Debug.LogWarning("⚠️ 找不到圖片，回到初始背景：" + fullPath);
            backgroundImage.sprite = originalSprite;
        }
    }

    public void StartBackgroundChange()
    {
        ChangeBackground("1.jpg"); // 永遠載入 1.jpg
    }
}
