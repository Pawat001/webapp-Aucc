"""
Novel Similarity Evaluation Pipeline
Extended evaluation with Precision, Recall, F1-Score, Confusion Matrix, and Threshold Analysis
"""

import os
import json
import glob
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix, classification_report
from collections import defaultdict
import warnings
warnings.filterwarnings('ignore')

# Import existing functions
try:
    from enhanced_pipeline import (
        read_txt, 
        detect_language, 
        enhanced_preprocess,
        make_vectorizer
    )
    print("✅ Imported enhanced_pipeline functions")
except ImportError:
    print("⚠️  enhanced_pipeline not found, using basic functions")
    
    def read_txt(path):
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def enhanced_preprocess(text, language='auto'):
        import re
        text = text.replace("\n", " ").replace("\r", " ")
        return re.sub(r"\s+", " ", text).strip().lower()


# ==========================================
# 1. DATASET SCALING: Load 30-50 files
# ==========================================

def load_scaled_dataset(
    db_root: str = "./database",
    max_files_per_genre: int = 20,
    genres: List[str] = None
) -> Tuple[List[str], List[str], Dict]:
    """
    Load scaled dataset (30-50+ files) for robust testing
    
    Args:
        db_root: Root directory containing genre folders
        max_files_per_genre: Maximum files per genre (default 20 for ~60 total)
        genres: List of genres to load (default: ['romance', 'horror', 'adventure'])
    
    Returns:
        texts: List of text contents
        labels: List of labels (genre names)
        metadata: Dictionary with file paths and genre info
    """
    if genres is None:
        genres = ['romance', 'horror', 'adventure']
    
    texts = []
    labels = []
    metadata = {
        'file_paths': [],
        'genres': {},
        'total_files': 0
    }
    
    print(f"\n📂 Loading scaled dataset from: {db_root}")
    print(f"   Target: {max_files_per_genre} files per genre × {len(genres)} genres = ~{max_files_per_genre * len(genres)} files\n")
    
    for genre in genres:
        genre_path = os.path.join(db_root, genre)
        if not os.path.isdir(genre_path):
            print(f"⚠️  Genre folder not found: {genre_path}")
            continue
        
        # Get all .txt files
        txt_files = glob.glob(os.path.join(genre_path, "*.txt"))
        
        # Limit files per genre
        selected_files = txt_files[:max_files_per_genre]
        
        print(f"   {genre:15s}: {len(selected_files):3d} files loaded")
        
        metadata['genres'][genre] = {
            'count': len(selected_files),
            'files': []
        }
        
        for txt_path in selected_files:
            try:
                text = read_txt(txt_path)
                if len(text.strip()) > 0:
                    texts.append(text)
                    labels.append(genre)
                    metadata['file_paths'].append(txt_path)
                    metadata['genres'][genre]['files'].append(os.path.basename(txt_path))
            except Exception as e:
                print(f"   ⚠️  Error loading {txt_path}: {e}")
    
    metadata['total_files'] = len(texts)
    
    print(f"\n✅ Total files loaded: {len(texts)}")
    print(f"   Distribution: {dict((g, metadata['genres'][g]['count']) for g in genres if g in metadata['genres'])}\n")
    
    # Minimum files warning
    if len(texts) < 6:
        print(f"⚠️  Warning: Only {len(texts)} files loaded. Recommend 10+ for robust evaluation.")
    
    return texts, labels, metadata


# ==========================================
# 2. GROUND TRUTH GENERATION
# ==========================================

def create_ground_truth(
    query_labels: List[str],
    db_labels: List[str],
    similarity_matrix: np.ndarray,
    k: int = 5
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Create Ground Truth for evaluation
    
    Logic:
    - TRUE POSITIVE: Query genre matches with Top-K result genre
    - FALSE POSITIVE: Query genre doesn't match with Top-K result genre
    
    Args:
        query_labels: Labels for query documents
        db_labels: Labels for database documents
        similarity_matrix: Similarity scores (query × database)
        k: Number of neighbors to consider
    
    Returns:
        y_true: Ground truth labels (1 = should match, 0 = should not match)
        y_pred: Predicted labels based on similarity
    """
    y_true = []
    y_pred = []
    
    for i, query_label in enumerate(query_labels):
        # Get top-K similar documents
        similarities = similarity_matrix[i]
        top_k_indices = np.argsort(similarities)[::-1][:k]
        
        for idx in top_k_indices:
            db_label = db_labels[idx]
            
            # Ground truth: 1 if same genre, 0 if different
            true_label = 1 if query_label == db_label else 0
            
            # Prediction: 1 (similar) - we're checking top-K results
            pred_label = 1
            
            y_true.append(true_label)
            y_pred.append(pred_label)
    
    return np.array(y_true), np.array(y_pred)


def create_threshold_ground_truth(
    query_labels: List[str],
    db_labels: List[str],
    similarity_matrix: np.ndarray,
    threshold: float = 0.7
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Create Ground Truth with threshold-based classification
    
    Args:
        query_labels: Labels for query documents
        db_labels: Labels for database documents
        similarity_matrix: Similarity scores
        threshold: Similarity threshold for positive classification
    
    Returns:
        y_true: Ground truth labels
        y_pred: Predicted labels based on threshold
    """
    y_true = []
    y_pred = []
    
    for i, query_label in enumerate(query_labels):
        for j, db_label in enumerate(db_labels):
            # Skip self-comparison if same index
            if i == j:
                continue
            
            similarity = similarity_matrix[i, j]
            
            # Ground truth: same genre = should be similar
            true_label = 1 if query_label == db_label else 0
            
            # Prediction: similarity above threshold = predicted similar
            pred_label = 1 if similarity >= threshold else 0
            
            y_true.append(true_label)
            y_pred.append(pred_label)
    
    return np.array(y_true), np.array(y_pred)


# ==========================================
# 3. EVALUATION METRICS
# ==========================================

def calculate_evaluation_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    threshold: float = 0.7
) -> Dict:
    """
    Calculate Precision, Recall, F1-Score
    
    Args:
        y_true: Ground truth labels
        y_pred: Predicted labels
        threshold: Threshold value used
    
    Returns:
        Dictionary with metrics
    """
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    
    # Confusion matrix values
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    
    # Additional metrics
    accuracy = (tp + tn) / (tp + tn + fp + fn) if (tp + tn + fp + fn) > 0 else 0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    
    metrics = {
        'threshold': threshold,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'accuracy': accuracy,
        'specificity': specificity,
        'true_positives': int(tp),
        'true_negatives': int(tn),
        'false_positives': int(fp),
        'false_negatives': int(fn),
        'total_samples': len(y_true)
    }
    
    return metrics


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    output_path: str,
    threshold: float = 0.7
):
    """
    Plot and save confusion matrix
    
    Args:
        y_true: Ground truth labels
        y_pred: Predicted labels
        output_path: Path to save figure
        threshold: Threshold value for title
    """
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Not Similar', 'Similar'],
                yticklabels=['Not Similar', 'Similar'],
                cbar_kws={'label': 'Count'})
    
    plt.title(f'Confusion Matrix (Threshold = {threshold:.2f})', fontsize=14, fontweight='bold')
    plt.ylabel('Actual (Ground Truth)', fontsize=12)
    plt.xlabel('Predicted', fontsize=12)
    
    # Add metrics annotation
    tn, fp, fn, tp = cm.ravel()
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    metrics_text = f'Precision: {precision:.3f}\nRecall: {recall:.3f}\nF1-Score: {f1:.3f}'
    plt.text(2.3, 0.5, metrics_text, fontsize=11, 
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Confusion matrix saved: {output_path}")


# ==========================================
# 4. THRESHOLD SENSITIVITY ANALYSIS
# ==========================================

def threshold_sensitivity_analysis(
    query_labels: List[str],
    db_labels: List[str],
    similarity_matrix: np.ndarray,
    thresholds: List[float] = None,
    output_dir: str = "./output"
) -> pd.DataFrame:
    """
    Perform threshold sensitivity analysis
    
    Tests multiple threshold values to find optimal operating point
    
    Args:
        query_labels: Query document labels
        db_labels: Database document labels
        similarity_matrix: Similarity scores matrix
        thresholds: List of thresholds to test (default: 0.1 to 0.9)
        output_dir: Output directory for plots
    
    Returns:
        DataFrame with metrics for each threshold
    """
    if thresholds is None:
        thresholds = np.arange(0.1, 1.0, 0.1)
    
    print(f"\n🔍 Running Threshold Sensitivity Analysis...")
    print(f"   Testing {len(thresholds)} threshold values: {[f'{t:.1f}' for t in thresholds]}\n")
    
    results = []
    
    for threshold in thresholds:
        # Create ground truth with this threshold
        y_true, y_pred = create_threshold_ground_truth(
            query_labels, db_labels, similarity_matrix, threshold
        )
        
        # Calculate metrics
        metrics = calculate_evaluation_metrics(y_true, y_pred, threshold)
        results.append(metrics)
        
        print(f"   Threshold {threshold:.2f}: "
              f"Precision={metrics['precision']:.3f}, "
              f"Recall={metrics['recall']:.3f}, "
              f"F1={metrics['f1_score']:.3f}")
    
    # Convert to DataFrame
    df_results = pd.DataFrame(results)
    
    # Find optimal threshold (highest F1-score)
    optimal_idx = df_results['f1_score'].idxmax()
    optimal_threshold = df_results.loc[optimal_idx, 'threshold']
    optimal_f1 = df_results.loc[optimal_idx, 'f1_score']
    
    print(f"\n✅ Optimal Threshold: {optimal_threshold:.2f} (F1-Score: {optimal_f1:.3f})\n")
    
    # Plot results
    plot_threshold_analysis(df_results, output_dir, optimal_threshold)
    
    # Save results
    csv_path = os.path.join(output_dir, "threshold_analysis.csv")
    df_results.to_csv(csv_path, index=False)
    print(f"✅ Threshold analysis saved: {csv_path}")
    
    return df_results


def plot_threshold_analysis(
    df_results: pd.DataFrame,
    output_dir: str,
    optimal_threshold: float
):
    """
    Plot threshold sensitivity analysis results
    
    Args:
        df_results: DataFrame with threshold analysis results
        output_dir: Output directory
        optimal_threshold: Optimal threshold value
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Plot 1: Precision, Recall, F1-Score vs Threshold
    ax1 = axes[0, 0]
    ax1.plot(df_results['threshold'], df_results['precision'], 
             marker='o', label='Precision', linewidth=2)
    ax1.plot(df_results['threshold'], df_results['recall'], 
             marker='s', label='Recall', linewidth=2)
    ax1.plot(df_results['threshold'], df_results['f1_score'], 
             marker='^', label='F1-Score', linewidth=2, linestyle='--')
    ax1.axvline(optimal_threshold, color='red', linestyle=':', 
                label=f'Optimal ({optimal_threshold:.2f})')
    ax1.set_xlabel('Threshold', fontsize=11)
    ax1.set_ylabel('Score', fontsize=11)
    ax1.set_title('Precision, Recall, F1-Score vs Threshold', fontsize=12, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Accuracy and Specificity vs Threshold
    ax2 = axes[0, 1]
    ax2.plot(df_results['threshold'], df_results['accuracy'], 
             marker='D', label='Accuracy', linewidth=2, color='green')
    ax2.plot(df_results['threshold'], df_results['specificity'], 
             marker='v', label='Specificity', linewidth=2, color='orange')
    ax2.axvline(optimal_threshold, color='red', linestyle=':', 
                label=f'Optimal ({optimal_threshold:.2f})')
    ax2.set_xlabel('Threshold', fontsize=11)
    ax2.set_ylabel('Score', fontsize=11)
    ax2.set_title('Accuracy and Specificity vs Threshold', fontsize=12, fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: True/False Positives/Negatives
    ax3 = axes[1, 0]
    ax3.plot(df_results['threshold'], df_results['true_positives'], 
             marker='o', label='True Positives', linewidth=2)
    ax3.plot(df_results['threshold'], df_results['false_positives'], 
             marker='s', label='False Positives', linewidth=2)
    ax3.plot(df_results['threshold'], df_results['false_negatives'], 
             marker='^', label='False Negatives', linewidth=2)
    ax3.axvline(optimal_threshold, color='red', linestyle=':', alpha=0.7)
    ax3.set_xlabel('Threshold', fontsize=11)
    ax3.set_ylabel('Count', fontsize=11)
    ax3.set_title('Classification Counts vs Threshold', fontsize=12, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # Plot 4: F1-Score with confidence band
    ax4 = axes[1, 1]
    ax4.plot(df_results['threshold'], df_results['f1_score'], 
             marker='o', label='F1-Score', linewidth=3, color='purple')
    ax4.axvline(optimal_threshold, color='red', linestyle='--', 
                linewidth=2, label=f'Optimal = {optimal_threshold:.2f}')
    ax4.axhline(df_results['f1_score'].max(), color='green', 
                linestyle=':', alpha=0.5, label=f'Max F1 = {df_results["f1_score"].max():.3f}')
    ax4.fill_between(df_results['threshold'], 
                      df_results['f1_score'] - 0.05, 
                      df_results['f1_score'] + 0.05, 
                      alpha=0.2, color='purple')
    ax4.set_xlabel('Threshold', fontsize=11)
    ax4.set_ylabel('F1-Score', fontsize=11)
    ax4.set_title('F1-Score Optimization', fontsize=12, fontweight='bold')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, "threshold_sensitivity_analysis.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Threshold analysis plot saved: {output_path}")


# ==========================================
# 5. KNN EXPLANATION & RANKING
# ==========================================

def explain_knn_system(
    similarity_matrix: np.ndarray,
    query_labels: List[str],
    db_labels: List[str],
    k: int = 5
) -> Dict:
    """
    Explain KNN system: Training Set, Labels, and Ranking process
    
    This function clarifies:
    1. Training Set = All documents in the database
    2. Labels = Genre labels for each document
    3. Function = Ranking (not Classification) - finds K most similar documents
    
    Args:
        similarity_matrix: Cosine similarity matrix (query × database)
        query_labels: Labels for query documents
        db_labels: Labels for database documents (Training Set)
        k: Number of neighbors
    
    Returns:
        Dictionary with KNN explanation and examples
    """
    explanation = {
        "system_type": "Instance-based Learning (Lazy Learning)",
        "algorithm": "K-Nearest Neighbors (KNN)",
        "task": "Similarity Ranking (not Classification)",
        "training_set": {
            "description": "All documents in the database",
            "size": len(db_labels),
            "labels": list(set(db_labels)),
            "label_distribution": {label: db_labels.count(label) for label in set(db_labels)}
        },
        "features": "TF-IDF Vectors (Term Frequency-Inverse Document Frequency)",
        "distance_metric": "Cosine Similarity",
        "output": f"Top-{k} most similar documents with similarity scores",
        "examples": []
    }
    
    # Add examples for first 3 queries
    for i in range(min(3, len(query_labels))):
        similarities = similarity_matrix[i]
        top_k_indices = np.argsort(similarities)[::-1][:k]
        
        example = {
            "query_index": i,
            "query_label": query_labels[i],
            "top_k_neighbors": []
        }
        
        for rank, idx in enumerate(top_k_indices, 1):
            example["top_k_neighbors"].append({
                "rank": rank,
                "database_index": int(idx),
                "label": db_labels[idx],
                "similarity_score": float(similarities[idx]),
                "match": query_labels[i] == db_labels[idx]
            })
        
        explanation["examples"].append(example)
    
    return explanation


# ==========================================
# 6. MAIN EVALUATION PIPELINE
# ==========================================

def run_evaluation_pipeline(
    db_root: str = "./database",
    max_files_per_genre: int = 20,
    k_neighbors: int = 5,
    thresholds: List[float] = None,
    output_dir: str = "./output"
) -> Dict:
    """
    Run complete evaluation pipeline
    
    Steps:
    1. Load scaled dataset (30-50+ files)
    2. Create TF-IDF vectors
    3. Calculate similarity matrix
    4. Create ground truth
    5. Calculate evaluation metrics (Precision, Recall, F1-Score)
    6. Generate confusion matrix
    7. Perform threshold sensitivity analysis
    8. Explain KNN system
    9. Generate comprehensive report
    
    Args:
        db_root: Database root directory
        max_files_per_genre: Files per genre (default 20 for ~60 total)
        k_neighbors: Number of neighbors for KNN
        thresholds: List of thresholds for sensitivity analysis
        output_dir: Output directory
    
    Returns:
        Dictionary with all results and metrics
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print("="*80)
    print("NOVEL SIMILARITY EVALUATION PIPELINE")
    print("="*80)
    
    # Step 1: Load scaled dataset
    texts, labels, metadata = load_scaled_dataset(
        db_root=db_root,
        max_files_per_genre=max_files_per_genre
    )
    
    if len(texts) < 6:
        raise ValueError(f"Not enough documents loaded ({len(texts)}). Need at least 6 files (2 per genre).")
    
    if len(texts) < 30:
        print(f"\n⚠️  Note: For academic evaluation, 30-50+ files recommended (currently: {len(texts)})")
        print(f"   Current setup is for Proof of Concept. Results may be less reliable.\n")
    elif len(texts) < 10:
        print(f"\n⚠️  WARNING: Only {len(texts)} documents loaded.")
        print("   For robust evaluation, recommend 30-50+ documents (10-20 per genre)")
        print("   Current results may not be statistically significant.\n")
    
    # Step 2: Preprocess texts
    print("🔄 Preprocessing texts...")
    processed_texts = []
    for text in texts:
        try:
            processed = enhanced_preprocess(text, language='auto')
            processed_texts.append(processed)
        except:
            processed_texts.append(text.lower())
    
    # Step 3: Create TF-IDF vectors
    print("🔄 Creating TF-IDF vectors...")
    vectorizer = TfidfVectorizer(
        max_features=5000,
        min_df=2,
        max_df=0.8,
        ngram_range=(1, 2)
    )
    tfidf_matrix = vectorizer.fit_transform(processed_texts)
    
    print(f"   TF-IDF Matrix shape: {tfidf_matrix.shape}")
    print(f"   Vocabulary size: {len(vectorizer.vocabulary_)}")
    
    # Step 4: Calculate similarity matrix
    print("🔄 Calculating similarity matrix...")
    similarity_matrix = cosine_similarity(tfidf_matrix)
    
    # Step 5: Create ground truth (using Top-K method)
    print(f"🔄 Creating ground truth (K={k_neighbors})...")
    y_true_knn, y_pred_knn = create_ground_truth(
        labels, labels, similarity_matrix, k=k_neighbors
    )
    
    # Step 6: Calculate metrics for default threshold (0.7)
    default_threshold = 0.7
    print(f"🔄 Calculating metrics (Threshold={default_threshold})...")
    y_true_threshold, y_pred_threshold = create_threshold_ground_truth(
        labels, labels, similarity_matrix, threshold=default_threshold
    )
    
    metrics_default = calculate_evaluation_metrics(
        y_true_threshold, y_pred_threshold, threshold=default_threshold
    )
    
    print(f"\n📊 Evaluation Metrics (Threshold = {default_threshold}):")
    print(f"   Precision: {metrics_default['precision']:.3f}")
    print(f"   Recall:    {metrics_default['recall']:.3f}")
    print(f"   F1-Score:  {metrics_default['f1_score']:.3f}")
    print(f"   Accuracy:  {metrics_default['accuracy']:.3f}")
    
    # Step 7: Generate confusion matrix
    print("\n🔄 Generating confusion matrix...")
    cm_path = os.path.join(output_dir, "confusion_matrix.png")
    plot_confusion_matrix(y_true_threshold, y_pred_threshold, cm_path, default_threshold)
    
    # Step 8: Threshold sensitivity analysis
    df_threshold_analysis = threshold_sensitivity_analysis(
        labels, labels, similarity_matrix, thresholds, output_dir
    )
    
    # Step 9: Explain KNN system
    print("🔄 Generating KNN explanation...")
    knn_explanation = explain_knn_system(
        similarity_matrix, labels, labels, k=k_neighbors
    )
    
    # Step 10: Generate comprehensive report
    print("🔄 Generating comprehensive report...")
    
    report = {
        "dataset_info": {
            "total_documents": len(texts),
            "genres": metadata['genres'],
            "files_per_genre": max_files_per_genre
        },
        "model_info": {
            "vectorizer": "TF-IDF",
            "vocabulary_size": len(vectorizer.vocabulary_),
            "max_features": 5000,
            "ngram_range": "(1, 2)"
        },
        "evaluation_metrics": {
            "default_threshold": default_threshold,
            "metrics": metrics_default,
            "k_neighbors": k_neighbors
        },
        "threshold_analysis": {
            "optimal_threshold": float(df_threshold_analysis.loc[df_threshold_analysis['f1_score'].idxmax(), 'threshold']),
            "optimal_f1_score": float(df_threshold_analysis['f1_score'].max()),
            "tested_thresholds": len(df_threshold_analysis)
        },
        "knn_explanation": knn_explanation,
        "output_files": {
            "confusion_matrix": cm_path,
            "threshold_analysis_plot": os.path.join(output_dir, "threshold_sensitivity_analysis.png"),
            "threshold_analysis_csv": os.path.join(output_dir, "threshold_analysis.csv")
        }
    }
    
    # Save report
    report_path = os.path.join(output_dir, "evaluation_report.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Evaluation report saved: {report_path}")
    
    # Generate markdown report
    generate_markdown_report(report, output_dir)
    
    print("\n" + "="*80)
    print("✅ EVALUATION PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*80)
    
    return report


def generate_markdown_report(report: Dict, output_dir: str):
    """Generate human-readable markdown report"""
    
    report_lines = [
        "# Novel Similarity Evaluation Report",
        "",
        "## Dataset Information",
        f"- **Total Documents:** {report['dataset_info']['total_documents']}",
        f"- **Files per Genre:** {report['dataset_info']['files_per_genre']}",
        "",
        "### Genre Distribution",
    ]
    
    for genre, info in report['dataset_info']['genres'].items():
        report_lines.append(f"- **{genre.capitalize()}:** {info['count']} files")
    
    report_lines.extend([
        "",
        "## Model Information",
        f"- **Vectorizer:** {report['model_info']['vectorizer']}",
        f"- **Vocabulary Size:** {report['model_info']['vocabulary_size']:,}",
        f"- **N-gram Range:** {report['model_info']['ngram_range']}",
        "",
        "## Evaluation Metrics",
        f"- **Default Threshold:** {report['evaluation_metrics']['default_threshold']}",
        f"- **K-Neighbors:** {report['evaluation_metrics']['k_neighbors']}",
        "",
        "### Performance Metrics",
        f"- **Precision:** {report['evaluation_metrics']['metrics']['precision']:.3f}",
        f"- **Recall:** {report['evaluation_metrics']['metrics']['recall']:.3f}",
        f"- **F1-Score:** {report['evaluation_metrics']['metrics']['f1_score']:.3f}",
        f"- **Accuracy:** {report['evaluation_metrics']['metrics']['accuracy']:.3f}",
        "",
        "### Confusion Matrix",
        f"- **True Positives:** {report['evaluation_metrics']['metrics']['true_positives']}",
        f"- **True Negatives:** {report['evaluation_metrics']['metrics']['true_negatives']}",
        f"- **False Positives:** {report['evaluation_metrics']['metrics']['false_positives']}",
        f"- **False Negatives:** {report['evaluation_metrics']['metrics']['false_negatives']}",
        "",
        "## Threshold Sensitivity Analysis",
        f"- **Optimal Threshold:** {report['threshold_analysis']['optimal_threshold']:.2f}",
        f"- **Optimal F1-Score:** {report['threshold_analysis']['optimal_f1_score']:.3f}",
        f"- **Tested Thresholds:** {report['threshold_analysis']['tested_thresholds']}",
        "",
        "## KNN System Explanation",
        f"- **System Type:** {report['knn_explanation']['system_type']}",
        f"- **Algorithm:** {report['knn_explanation']['algorithm']}",
        f"- **Task:** {report['knn_explanation']['task']}",
        f"- **Training Set Size:** {report['knn_explanation']['training_set']['size']}",
        f"- **Distance Metric:** {report['knn_explanation']['distance_metric']}",
        "",
        "## Output Files",
    ])
    
    for key, path in report['output_files'].items():
        report_lines.append(f"- **{key}:** `{path}`")
    
    report_lines.append("")
    
    # Save markdown
    md_path = os.path.join(output_dir, "EVALUATION_REPORT.md")
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"✅ Markdown report saved: {md_path}")


# ==========================================
# MAIN
# ==========================================

def main():
    parser = argparse.ArgumentParser(
        description="Novel Similarity Evaluation Pipeline with Scaled Dataset"
    )
    parser.add_argument("--db", default="./database",
                       help="Database root folder")
    parser.add_argument("--max_files", type=int, default=20,
                       help="Maximum files per genre (default: 20 for ~60 total)")
    parser.add_argument("--k", type=int, default=5,
                       help="Number of neighbors for KNN")
    parser.add_argument("--out", default="./output",
                       help="Output directory")
    
    args = parser.parse_args()
    
    # Define thresholds for sensitivity analysis
    thresholds = np.arange(0.1, 1.0, 0.1)
    
    try:
        results = run_evaluation_pipeline(
            db_root=args.db,
            max_files_per_genre=args.max_files,
            k_neighbors=args.k,
            thresholds=thresholds,
            output_dir=args.out
        )
        
        print("\n📋 All evaluation files generated successfully!")
        print(f"\n📂 Check output directory: {args.out}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
