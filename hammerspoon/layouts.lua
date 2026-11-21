return {
    {
        name = 'Focused',
        cells = {
          { '10,1 40x18' },
        },
        apps = {
          Safari = { cell = 1 },
          Chrome = { cell = 1 },
          TablePlus = { cell = 1 },
          Code = { cell = 1 },
          Obsidian = { cell = 1 },
          Amp = { cell = 1 },
        },
    },
    {
        name = 'Split Half',
        cells = {
            { '5,1 25x18' },
            { '30,1 25x18' },
        },
        apps = {
            Safari = { cell = 1, open = true },
            Chrome = { cell = 1 },
            TablePlus = { cell = 1 },
            Obsidian = { cell = 1 },
            Code = { cell = 2 },
            Amp = { cell = 2 },
        },
    },
    {
        name = 'Split Narrow',
        cells = {
          { '0,0 10x20', positions.sixths.left },
          { '10,0 53x20', positions.fiveSixths.right },
        },
        apps = {
          Code = { cell = 2 },
          Safari = { cell = 2 },
          Chrome = { cell = 2 },
          Obsidian = { cell = 2 },
          Amp = { cell = 2 },
        },
    },
    {
        name = 'Code Review',
        cells = {
            { '0,0 20x20', '20,0 40x20' },
            { '20,0 50x20', '20,0 40x20' },
        },
        apps = {
            Safari = { cell = 1 },
            Chrome = { cell = 1 },
            Amp = { cell = 1 },
        },
    },
}
