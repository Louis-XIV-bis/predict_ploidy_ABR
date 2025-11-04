import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import sys
import re 

def plot_histogram(binned_df: pd.DataFrame, path: str) -> None:

    """
    Create a histogram for the given ABR values.
    
    Args:
        binned_df (pd.DataFrame): Talble with binned ABR values.
        path (str): Path to save the plot.
    """
    
    # Extrain the striain name from the output file 
    strain_match = re.search(r"results/hist_ABR/(.+)_ABR_filtered_hist\.png", path) 
    strain = strain_match.group(1)
    
    # Extract bins from the column labels
    bin_labels = list(binned_df.columns)

    # Extract counts from the first row
    counts = binned_df.iloc[0].tolist()

    # Convert labels to midpoints for plotting
    mids = []
    for lab in bin_labels:
        lo, hi = lab.strip('[]').split('-')
        lo = float(lo)
        hi = float(hi)
        mids.append((lo + hi)/2)

    sns.set(style="whitegrid") 

    plt.figure(figsize=(6,4))
    plt.bar(mids, counts, width=0.05)   # width matches bin size (0.05)
    plt.title(strain)

    plt.xlim(0,1)
    plt.xticks([i * 0.1 for i in range(11)]) # Set x-axis ticks every 0.1
    plt.xlabel('Allele balance ratio (ABR)')
    plt.ylabel('Count')

    plt.show()
    plt.savefig(path, bbox_inches='tight')
    plt.close()

def main() -> None:
    """
    Main function to load data, compute ABR, and save the updated dataset.
    """
    # Check for correct number of arguments
    if len(sys.argv) != 3:
        print("Usage: python filter_ABR.py <input_file> <output_file>")
        sys.exit(1)

    # Define input and output paths
    input_file = sys.argv[1]
    output_file = sys.argv[2]

    # Load the dataset
    df = pd.read_csv(input_file, sep=',', low_memory=False)
    
    # Plot the ABR hist with filtered ABR values
    plot_histogram(df, output_file)

if __name__ == "__main__":
    main()