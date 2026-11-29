"""Python script template."""


class Thing:
    """ Thing """

    def __init__(self, name, number=0):
        """ Initialise attributes on Thing creation """
        self.name = name
        self.number = number


def test_things(number_of_things):
    """ Create Things and check their attributes """
    things = [Thing(f'Name{n}', number=n) for n in range(number_of_things)]

    for i, thing in enumerate(things):
        assert thing.name == f'Name{i}'
        assert thing.number == i


def main():
    """ Run tests on Things """
    print('Testing Things')

    test_things(0)
    test_things(1)
    test_things(3)

    print('Things are fine')


if __name__ == '__main__':
    main()
