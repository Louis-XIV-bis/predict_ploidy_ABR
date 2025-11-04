from typing import Dict, Tuple
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import sys
import re 
import ast 

chr_names = {
    'ref|NC_001133|': 'chr1',
    'ref|NC_001134|': 'chr2',
    'ref|NC_001135|': 'chr3',
    'ref|NC_001136|': 'chr4',
    'ref|NC_001137|': 'chr5',
    'ref|NC_001138|': 'chr6',
    'ref|NC_001139|': 'chr7',
    'ref|NC_001140|': 'chr8',
    'ref|NC_001141|': 'chr9',
    'ref|NC_001142|': 'chr10',
    'ref|NC_001143|': 'chr11',
    'ref|NC_001144|': 'chr12',
    'ref|NC_001145|': 'chr13',
    'ref|NC_001146|': 'chr14',
    'ref|NC_001147|': 'chr15',
    'ref|NC_001148|': 'chr16'
}

segment_lengths = {
    'chr1': 230218,
    'chr2': 813184,
    'chr3': 316620,
    'chr4': 1531933,
    'chr5': 576874,
    'chr6': 270161,
    'chr7': 1090940,
    'chr8': 562643,
    'chr9': 439888,
    'chr10': 745751,
    'chr11': 666816,
    'chr12': 1078177,
    'chr13': 924431,
    'chr14': 784333,
    'chr15': 1091291,
    'chr16': 948066
}


def preprocess_data(df: pd.DataFrame, chr_names: dict) -> pd.DataFrame:
    """
    Process the input table in order to have cleaner version for plot of
    ABR along the genome: 
    - rename CHROM using mapping dict
    - explode ABR list → 1 ABR per row
    - return clean 3-column dataframe: chrom, pos, abr
    """

    # Rename chromosomes
    df = df.copy()
    df['CHROM'] = df['CHROM'].map(chr_names).fillna(df['CHROM'])

    # Ensure ABR column is a list
    df['ABR'] = df['ABR'].apply(lambda x: ast.literal_eval(x) if isinstance(x,str) else x)

    # Explode list values to multiple rows
    df = df.explode('ABR', ignore_index=True)

    # Convert ABR cell to float
    df['ABR'] = df['ABR'].astype(float)

    # Keep only needed columns
    df = df[['CHROM','POS','ABR']]

    return df

def assign_genome_x(df: pd.DataFrame, segment_lengths: Dict[str, int]) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Maps chromosome + position to a single continuous genome-wide X coordinate.

    This function linearizes chromosome space by computing cumulative start offsets
    based on chromosome lengths, then adds position to the offset so every SNP has
    a unique 1D genomic coordinate.

    Args:
        df (pd.DataFrame): Input dataframe. Requires columns: 'CHROM', 'POS'.
        segment_lengths (dict): Dict mapping chromosome name to chromosome length.

    Returns:
        (pd.DataFrame, dict):
            - same dataframe but with new column 'x' (genome coordinate)
            - dict of chromosome start offsets in genome-space
    """

    # Enforce chromosome numeric order: chr1 < chr2 < ... < chr16
    chrom_order = sorted(segment_lengths.keys(), key=lambda x: int(x.replace('chr', '')))

    # Cumulative offsets -> where each chromosome starts on X
    offset = {}
    cum = 0
    for c in chrom_order:
        offset[c] = cum
        cum += segment_lengths[c]

    # Compute genome x coordinate for every row
    df = df.copy()
    df['x'] = df.apply(lambda r: offset[r['CHROM']] + r['POS'], axis=1)

    return df, offset


def plot_genome_ABR(df: pd.DataFrame, segment_lengths: Dict[str, int], outpath: str) -> None:
    """
    Plot ABR values across the linearized genome axis.

    X-axis = genome coordinate (chromosomes concatenated in order)
    Y-axis = ABR value (0→1)
    One point per position.
    Chromosome boundaries are drawn as vertical bars.

    Args:
        df (pd.DataFrame): Clean exploded dataframe. Requires columns: CHROM, POS, ABR.
        segment_lengths (dict): chromosome length in bp.
        outpath (str): file path to save the figure.
    """
    
    df2, offset = assign_genome_x(df, segment_lengths)

    chroms = sorted(segment_lengths.keys(), key=lambda x: int(x.replace('chr','')))
    mids = [offset[c] + segment_lengths[c]/2 for c in chroms]

    plt.figure(figsize=(12, 3.5))
    plt.scatter(df2['x'], df2['ABR'], s=1)
    
    # Set plot title to be the strain name extracted from the output file
    strain_match = re.search(r"results/ABR_per_chr/(.+)_ABR_filtered_gw\.png", outpath) 
    strain = strain_match.group(1)
    plt.title(strain)
    
    # Lock x range to exactly genome space
    xmin = df2['x'].min()
    xmax = df2['x'].max()
    plt.xlim(xmin, xmax)

    # Internal boundaries only (no line at 0 and no line at end)
    boundaries = [offset[c] for c in chroms[1:]]

    for b in boundaries:
        plt.axvline(x=b, linewidth=0.9, color='black')

    plt.ylim(0,1)
    plt.yticks([i/10 for i in range(11)])

    plt.xticks(mids, chroms, rotation=45)

    plt.xlabel('Genome position')
    plt.ylabel('Allele balance ratio (ABR)')

    plt.tight_layout()
    plt.savefig(outpath, bbox_inches='tight')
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
    df = pd.read_csv(input_file, sep='\t', low_memory=False)
    
    # Preprocess the dataset
    clean_df = preprocess_data(df, chr_names)

    # Plot the ABR hist along the genome
    plot_genome_ABR(clean_df, segment_lengths, output_file)

if __name__ == "__main__":
    main()