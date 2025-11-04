# Filter sites with allele ABR not matching some assumptions
rule ABR_per_chr:
    priority: 6
    input:
        "results/ABR_filtered/{sample}_ABR_filtered.tsv",
    output:
        "results/ABR_per_chr/{sample}_ABR_filtered_gw.png",
    conda:
        "../envs/python.yaml"
    threads: resources["plot_ABR_gw"]["cpu_tasks"]
    resources:
        slurm_partition=resources["plot_ABR_gw"]["partition"],
        mem_mb=resources["plot_ABR_gw"]["memory"],
        tasks=resources["plot_ABR_gw"]["tasks"],
        cpus_per_task=resources["plot_ABR_gw"]["cpu_tasks"],
        jobname=resources["plot_ABR_gw"]["jobname"],
    log:
        stdout="logs/plot_ABR_gw_{sample}.stdout", stderr="logs/plot_ABR_gw_{sample}.stderr"
    shell:
        '''
        python workflow/scripts/ABR_per_chr.py "{input}" "{output}" > "{log.stdout}" 2> "{log.stderr}"
        ''' 