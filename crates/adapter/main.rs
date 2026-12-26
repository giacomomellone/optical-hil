// Fixed pose follows OPOSSUM's folding mirror alignment experiment.
use nalgebra::Point2;
use opossum_core::{
    analyzers::{AnalyzerType, RayTraceConfig},
    core_optics::{OpticNode, node_attr::NodePositioning},
    degree,
    distributions::{energy::General2DGaussian, position::Hexapolar, spectral::LaserLines},
    joule, micrometer, millimeter, nanometer,
    nodes::{NodeGroup, SourcePort, SpotDiagram, ThinMirror},
    opm_document::{OpmDocument, optimization::RotationAxis},
    prelude::{CollimatedSrc, RayDataSource},
    utils::geom_transformation::Isometry,
};
type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

fn run(angles: &[f64], label: &str) -> Result<()> {
    let mut group = NodeGroup::new("Fixed camera");
    let source = group.add_node(SourcePort::new("source"))?;
    let mirror = group.add_node(ThinMirror::new("steering"))?;
    let mut detector = SpotDiagram::new("camera")?;
    detector.set_positioning(NodePositioning::Absolute(Isometry::new(
        millimeter!(0., 100., 100.),
        degree!(-90., 0., 0.),
    )?))?;
    let camera = group.add_node(detector)?;
    group.connect_nodes(source, "output_1", mirror, "input_1", millimeter!(100.))?;
    group.connect_nodes(mirror, "output_1", camera, "input_1", millimeter!(100.))?;
    let mut doc = OpmDocument::new(group);
    let mut config = RayTraceConfig::default();
    let gaussian = General2DGaussian::new(
        joule!(1.),
        Point2::origin(),
        Point2::new(micrometer!(150.), micrometer!(150.)),
        1.,
        degree!(0.),
        false,
    )?;
    config.map_source(
        source,
        RayDataSource::Collimated(CollimatedSrc::new(
            Hexapolar::new(millimeter!(0.8), 80)?.into(),
            gaussian.into(),
            LaserLines::new(vec![(nanometer!(1000.), 1.)])?.into(),
        ))
        .into(),
    );
    doc.add_analyzer(AnalyzerType::RayTrace(config));
    for (frame, &angle) in angles.iter().enumerate() {
        let mut pose = Isometry::identity();
        pose.set_rotation_of_axis(
            RotationAxis::Pitch,
            degree!(45. + (angle * 0.001).to_degrees()),
        )?;
        doc.scenery_mut()
            .with_node_attr_mut(mirror, |attr| attr.set_alignment(pose))?;
        doc.analyze_headless()?;
        let node = doc.scenery().node(camera)?;
        let rays = node
            .as_analyzable()
            .as_any()
            .downcast_ref::<SpotDiagram>()
            .and_then(SpotDiagram::transformed_rays)
            .ok_or("missing detector rays")?;
        for ray in rays.iter().filter(|r| r.valid()) {
            let p = ray.position();
            println!(
                "{label},{frame},{angle},{},{},{}",
                p.y.get::<uom::si::length::micrometer>(),
                p.x.get::<uom::si::length::micrometer>(),
                ray.energy().get::<uom::si::energy::joule>()
            );
        }
    }
    Ok(())
}

fn main() -> Result<()> {
    println!("scene,frame,mrad,x_um,y_um,joules");
    let args = std::env::args()
        .skip(1)
        .map(|arg| arg.parse())
        .collect::<std::result::Result<Vec<f64>, _>>()?;
    if !args.is_empty() {
        return run(&args, "command");
    }
    let sequence = [0., 1., -1., 0.];
    run(&sequence, "reuse")?;
    run(&sequence, "repeat")?;
    for (index, angle) in sequence.iter().enumerate() {
        run(&[*angle], &format!("fresh{index}"))?;
    }
    Ok(())
}
