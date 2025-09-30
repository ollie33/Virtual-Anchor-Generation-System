using System;

public class WAV
{
    public float[] LeftChannel { get; private set; }
    public int ChannelCount { get; private set; }
    public int SampleCount { get; private set; }
    public int Frequency { get; private set; }

    public WAV(byte[] wavData)
    {
        // 解析 `WAV` 標頭資訊
        ChannelCount = BitConverter.ToInt16(wavData, 22);
        Frequency = BitConverter.ToInt32(wavData, 24);
        int bitsPerSample = BitConverter.ToInt16(wavData, 34);
        int subchunk2Size = BitConverter.ToInt32(wavData, 40);
        int dataStart = 44; // `WAV` 音訊數據從第 44 個 byte 開始

        int sampleSize = bitsPerSample / 8;
        int totalSamples = subchunk2Size / sampleSize;

        LeftChannel = new float[totalSamples];

        for (int i = 0; i < totalSamples; i++)
        {
            int sampleIndex = dataStart + (i * sampleSize);
            short sampleValue = BitConverter.ToInt16(wavData, sampleIndex);
            LeftChannel[i] = sampleValue / 32768.0f; // 轉換為浮點數 (-1.0 ~ 1.0)
        }

        SampleCount = totalSamples;
    }
}
