import pandas as pd
from openai import OpenAI
from sklearn.model_selection import train_test_split
import json
import os
from api_key.api import DeepSeek_api

label = {0: '低端机-1500', 1: '中低端机-2500', 2: '中⾼端机-3500', 3: '⾼端机-4500'}
csv_path = './data/手机价格预测.csv'

class DeepSeekPredictor:
    def __init__(self,csv_path,api_key = None,extract = 0.25):
        self.client,_ = DeepSeek_api()

        df = pd.read_csv(csv_path)
        train_data,_ = train_test_split(df,train_size=extract,random_state=42,stratify=df['price_range'])
        data_csv = train_data.to_csv(index=False)

        self.system_prompt = f"""
        你是⼀个专业的⼆⼿⼿机估价专家。请根据⼿机的 20 项硬件参数，预测它的价格区间（0=低端机, 1=中低端机,2=中⾼端机, 3=⾼端机）
        【历史成交参考案例（共 {len(train_data)} 条，CSV格式，最后⼀列 price_range 为真实价格区间）】：{data_csv}
        [输出要求]:
        1. 仔细对⽐参考案例中各硬件参数（重点关注 fc、clock_speed、n_cores等核⼼配置）与 price_range 的对应规则
        2. 严格以 JSON 格式输出，必须包含以下两个字段：
                {{
                "price_range": 0到3之间的整数,
                "reason": "⽤⼀句简明扼要的话说明估价核⼼依据"
                }}
        3.自己计算出预测差值，我在label中分别标出来各个预测的对应机型的价格，根据这个计算出最后的差值
        """

    def predict_one(self,phone_features):
            phone_json = json.dumps(phone_features, ensure_ascii=False)
            user_prompt = f"请评估以下⼿机的价格区间：\n{phone_json}"
            response = self.client.chat.completions.create(
                model="deepseek-v4-pro",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.0
            )

            ai_result = json.loads(response.choices[0].message.content)
            pred_class = int(ai_result["price_range"])
            return {
                "price_range": pred_class,
                "price_label": label.get(pred_class, "未知档位"),
                "reason": ai_result.get("reason", "⽆"),
                "model_source": "deepseek-v4-pro",
            }