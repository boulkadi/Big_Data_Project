import argparse

from pyspark.ml import Pipeline, PipelineModel
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import MulticlassClassificationEvaluator
from pyspark.ml.feature import (
    HashingTF,
    IDF,
    IndexToString,
    StopWordsRemover,
    StringIndexer,
    Tokenizer,
)

import config
from common import build_session


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Level 2 : entraîne le classifieur d'offres d'emploi avec Spark MLlib"
    )
    parser.add_argument("--train-csv", default=str(config.TRAIN_CSV))
    args = parser.parse_args()

    spark = build_session("TrainJobClassifier")
    df = spark.read.csv(args.train_csv, header=True, inferSchema=True).select("text", "label")
    print(f"Dataset : {df.count()} offres labellisées")
    df.groupBy("label").count().orderBy("label").show(truncate=False)

    train, test = df.randomSplit([0.8, 0.2], seed=42)

    indexer_model = StringIndexer(
        inputCol="label", outputCol="label_idx", handleInvalid="skip"
    ).fit(df)
    labels = indexer_model.labels

    tokenizer = Tokenizer(inputCol="text", outputCol="words")
    remover = StopWordsRemover(
        inputCol="words",
        outputCol="filtered",
        stopWords=StopWordsRemover.loadDefaultStopWords("french"),
    )
    hashing_tf = HashingTF(inputCol="filtered", outputCol="tf", numFeatures=1 << 14)
    idf = IDF(inputCol="tf", outputCol="features", minDocFreq=2)
    lr = LogisticRegression(
        labelCol="label_idx",
        featuresCol="features",
        maxIter=100,
        regParam=0.05,
        family="multinomial",
    )
    to_label = IndexToString(inputCol="prediction", outputCol="domaine", labels=labels)

    pipeline = Pipeline(
        stages=[indexer_model, tokenizer, remover, hashing_tf, idf, lr, to_label]
    )
    model = pipeline.fit(train)

    predictions = model.transform(test)
    evaluator_acc = MulticlassClassificationEvaluator(
        labelCol="label_idx", predictionCol="prediction", metricName="accuracy"
    )
    evaluator_f1 = MulticlassClassificationEvaluator(
        labelCol="label_idx", predictionCol="prediction", metricName="f1"
    )
    print(f"Accuracy (test) : {evaluator_acc.evaluate(predictions):.4f}")
    print(f"F1 (test)       : {evaluator_f1.evaluate(predictions):.4f}")
    print(f"Classes indexées : {list(enumerate(labels))}")
    print("Matrice de confusion (label réel x domaine prédit) :")
    predictions.groupBy("label", "domaine").count().orderBy("label", "domaine").show(
        truncate=False
    )

    inference_model = PipelineModel(stages=model.stages[1:])
    config.MODEL_DIR.mkdir(parents=True, exist_ok=True)
    inference_model.write().overwrite().save(str(config.MODEL_PATH))
    print(f"Modèle d'inférence sauvegardé dans {config.MODEL_PATH}")
    spark.stop()


if __name__ == "__main__":
    main()
