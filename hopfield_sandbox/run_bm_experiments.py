"""Fixed examples for the three-neuron BM course demonstration."""
import json
from pathlib import Path
from backend.boltzmann import BoltzmannMachine, demo_bm


def main():
    folder = Path(__file__).parent / 'results'
    folder.mkdir(exist_ok=True)
    reports = []
    for index, name in enumerate(('default', 'uniform', 'low_temperature', 'high_temperature')):
        model = BoltzmannMachine(*demo_bm(index))
        model.run()
        report = model.report()
        report['name'] = name
        reports.append(report)
        print(name, 'T=', model.config.temperature, 'mode=', report['most_probable_states'],
              'Pmax=', round(report['max_probability'], 6), 'law TV=', report['law_tv'],
              'sample TV=', round(report['empirical_tv'], 6), 'last=', report['last_state'])
    (folder / 'bm_verified_experiments.json').write_text(
        json.dumps(reports, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Saved results/bm_verified_experiments.json')


if __name__ == '__main__':
    main()
