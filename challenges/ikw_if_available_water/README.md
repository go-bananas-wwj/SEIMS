# Challenge: IKW_IF availableWater 硬上限问题

## 问题描述
IKW_IF 模块中 `potentialFlowVol > availableWater` 的硬上限严重限制了壤中流，
导致 Andrews Forest  storm 模拟峰现时间严重滞后（TTP≈68h）。

## 修改方案
对于 macropore-rich 土壤（如 HJ Andrews 火山灰土壤），macropore 允许水
通过大孔隙排走，有效田间持水量应低于正常 FC。

修改 `InterFlow_IKW.cpp`：
```cpp
float effectiveFC = m_fieldCapacity[id][j];
if (m_macroporeFactor > 1.0f) {
    float fc_reduction = 1.0f - 0.5f * log10(m_macroporeFactor) / 3.0f;
    if (fc_reduction < 0.3f) fc_reduction = 0.3f;
    effectiveFC *= fc_reduction;
}
float availableWater = (m_soilWtrSto[id][j] - effectiveFC) * soilVolumn;
```

## 测试配置
- 基准：MACROPORE_FACTOR=0（修改不生效）
- 测试：MACROPORE_FACTOR=10（effectiveFC = FC * 0.833）
