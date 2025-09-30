using System.Collections;
using System.IO;
using UnityEngine;
using Live2D.Cubism.Framework.MouthMovement;

public class AudioPlayer : MonoBehaviour
{
    public string audioFilePath = "Assets/audio/audio.wav";

    public SubtitleManager subtitleManager;

    private AudioSource audioSource;
    private CubismMouthController mouthController;

    void Start()
    {
        audioSource = gameObject.AddComponent<AudioSource>();
        mouthController = GetComponent<CubismMouthController>();
    }

    public void PlayAudio()
    {
        if (!File.Exists(audioFilePath))
        {
            Debug.LogError("音檔不存在: " + audioFilePath);
            return;
        }

        byte[] audioData = File.ReadAllBytes(audioFilePath);
        WAV wav = new WAV(audioData);
        AudioClip audioClip = AudioClip.Create("MyAudio", wav.SampleCount, 1, wav.Frequency, false);
        audioClip.SetData(wav.LeftChannel, 0);

        audioSource.clip = audioClip;
        audioSource.Play();
        subtitleManager.StartSubtitles();


        Debug.Log("🎵 音檔播放中: " + audioFilePath);

        StartCoroutine(UpdateLipSync());
    }

    private IEnumerator UpdateLipSync()
    {
        float[] samples = new float[512];
        float lastRms = 0f;
        float velocityBuffer = 0f;

        while (audioSource.isPlaying)
        {
            audioSource.GetOutputData(samples, 0);
            float total = 0f;

            for (int i = 0; i < samples.Length; ++i)
            {
                total += samples[i] * samples[i];
            }

            float rms = Mathf.Sqrt(total / samples.Length);
            rms = Mathf.Clamp(rms, 0.0f, 1.0f);
            rms = Mathf.SmoothDamp(lastRms, rms, ref velocityBuffer, 0.05f);

            mouthController.MouthOpening = rms * 3.0f;
            lastRms = rms;

            yield return null;
        }
    }
    public float GetCurrentTime()
    {
        if (audioSource != null && audioSource.isPlaying)
        {
            return audioSource.time;
        }
        return 0f;
    }

}
